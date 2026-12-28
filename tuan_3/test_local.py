"""Week 3 regression tests using the original Lambda handler and local fixtures."""
import hashlib
import importlib.util
import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import verify_aws

UTC = timezone.utc
WEEK2 = Path(__file__).resolve().parent.parent / "tuan_2"
ORIGIN = "https://example-bucket.s3.us-east-1.amazonaws.com"
TOKEN = "offline-test-only"


class ReaderRegression(unittest.TestCase):
    def setUp(self):
        self.now = datetime.now(UTC)
        self.reads = []
        self.aws_services = []
        self.items = {}
        self.query_pages = []

        def resource(name):
            self.aws_services.append(name)
            self.assertEqual(name, "dynamodb")
            return SimpleNamespace(Table=lambda _: self)

        def client(name, **kwargs):
            self.fail(f"Reader unexpectedly requested AWS client {name}")

        env = {"TABLE_NAME": "offline", "TOKEN_EXPIRES_AT": "4102444800", "TOKEN_HASH": hashlib.sha256(TOKEN.encode()).hexdigest(),
               "UI_ORIGIN": ORIGIN, "AWS_REGION": "us-east-1"}
        spec = importlib.util.spec_from_file_location("week2_reader", WEEK2 / "reader.py")
        self.reader = importlib.util.module_from_spec(spec)
        env_patch = patch.dict(os.environ, env)
        env_patch.start()
        self.addCleanup(env_patch.stop)
        with patch.dict(sys.modules, {"boto3": SimpleNamespace(resource=resource, client=client)}):
            spec.loader.exec_module(self.reader)

        self.args = {"region": "us-east-1", "startDate": "2026-01-01", "endDate": "2026-01-02"}

    def get_item(self, Key, ConsistentRead):
        self.assertTrue(ConsistentRead)
        key = Key["PK"], Key["SK"]
        self.reads.append(key)
        return {"Item": self.items[key]} if key in self.items else {}

    def query(self, **kwargs):
        self.assertTrue(self.query_pages)
        page = self.query_pages.pop(0)
        self.assertEqual(kwargs.get("ExclusiveStartKey"), page[0])
        return page[1]

    def snapshot(self, source, age_minutes, count=0, outcome="EMPTY"):
        pk = f"INV#us-east-1#{source}"
        value = {"observedAt": (self.now - timedelta(minutes=age_minutes)).isoformat(),
                 "versionKey": "2026-01-01T00:00:00.000Z#event", "payload": {"running": count},
                 "outcome": outcome}
        self.items[(pk, "LATEST")] = value
        return value

    def call(self, number=1, token=TOKEN, args=None):
        headers = {"Origin": ORIGIN}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        event = {"headers": headers, "queryStringParameters": self.args if args is None else args,
                 "requestContext": {"requestId": f"offline-{number}"}}
        log = io.StringIO()
        with redirect_stdout(log):
            result = self.reader.handler(event, SimpleNamespace(aws_request_id=f"test-{number}"))
        return result["statusCode"], json.loads(result["body"]), json.loads(log.getvalue().splitlines()[-1])

    def test_fresh_empty_stale_and_missing_in_one_api_response(self):
        self.snapshot("EC2", 5, 2, "OK")
        old = self.snapshot("RDS", 90, 3, "OK")
        self.snapshot("EKS", 10)
        code, body, _ = self.call()
        self.assertEqual(code, 200)
        inventory = body["inventory"]
        self.assertEqual(inventory["EC2"]["status"], "OK")
        self.assertEqual(inventory["EC2"]["data"]["running"], 2)
        self.assertEqual(inventory["RDS"]["status"], "STALE")
        self.assertEqual(inventory["RDS"]["observedAt"], old["observedAt"])
        self.assertEqual(inventory["RDS"]["data"]["running"], 3)
        self.assertEqual(inventory["EKS"]["status"], "EMPTY")
        self.assertEqual(inventory["EKS"]["data"]["running"], 0)
        self.assertEqual(inventory["SAGEMAKER"]["status"], "NO_DATA")
        self.assertNotIn("data", inventory["SAGEMAKER"])

    def test_latest_read_survives_newer_collection_failure(self):
        previous = self.snapshot("EC2", 5, 2, "OK")
        self.items[("INV#us-east-1#EC2", "LAST_ATTEMPT")] = {
            "versionKey": "2026-01-01T00:15:00.000Z#failure", "outcome": "ERROR", "errorCode": "AccessDenied"}
        self.items[("INV#us-east-1#RDS", "LAST_ATTEMPT")] = {
            "versionKey": "2026-01-01T00:15:00.000Z#failure", "outcome": "ERROR", "errorCode": "AccessDenied"}
        _, body, _ = self.call()
        self.assertEqual(body["inventory"]["EC2"]["status"], "STALE")
        self.assertEqual(body["inventory"]["EC2"]["observedAt"], previous["observedAt"])
        self.assertEqual(body["inventory"]["EC2"]["data"], previous["payload"])
        self.assertEqual(body["inventory"]["RDS"]["status"], "ERROR")
        self.assertNotIn("data", body["inventory"]["RDS"])

    def test_rotation_and_expiration(self):
        with patch.dict(os.environ, TOKEN_EXPIRES_AT="100", TOKEN_HASH=hashlib.sha256(b"replacement").hexdigest()):
            with patch.object(self.reader.time,"time",return_value=99):
                self.assertEqual(self.call()[0],401)
                self.assertEqual(self.call(token="replacement")[0],200)
            with patch.object(self.reader.time,"time",return_value=100):
                self.assertEqual(self.call(token="replacement")[0],401)

    def test_bad_token_or_values_do_not_read_dynamo(self):
        for token, args, expected in (("", self.args, 401), ("invalid", self.args, 401),
                                      (TOKEN, {**self.args, "region": "us-west-2"}, 400),
                                      (TOKEN, {**self.args, "endDate": "2026-02-30"}, 400)):
            with self.subTest(expected=expected, region=args["region"]):
                code, _, log = self.call(token=token, args=args)
                self.assertEqual(code, expected)
                self.assertFalse(log["dynamoRead"])
        self.assertEqual(self.reads, [])

    def test_history_paginates_and_filters_expired_items(self):
        pk = "INV#us-east-1#EC2"
        snapshot = self.snapshot("EC2", 15)
        expiry = int(self.now.timestamp())
        cursor = {"PK": pk, "SK": "snapshot"}
        self.query_pages = [
            (None, {"Items": [{**snapshot, "expiresAt": expiry - 1}], "LastEvaluatedKey": cursor}),
            (cursor, {"Items": [{**snapshot, "expiresAt": expiry + 60}]}),
        ]
        start, end = (datetime.fromisoformat(self.args[key]).date() for key in ("startDate", "endDate"))
        history = self.reader.history_view(pk, start, end)
        self.assertEqual(self.query_pages, [])
        self.assertEqual(len(history["snapshots"]), 1)
        self.assertEqual(history["snapshots"][0]["observedAt"], snapshot["observedAt"])
        self.assertFalse(history["truncated"])

    def test_source_cursor_continues_after_100_and_rejects_bad_keys(self):
        pk = "INV#us-east-1#EC2"
        args = {**self.args, "history": "1", "source": "EC2"}
        for change in ({"source": "BAD"}, {"before": "other"}, {"before": "2025-12-31T23:59:59.000Z#old"}):
            self.assertEqual(self.call(args={**args, **change})[0], 400)
        snap = self.snapshot("EC2", 15)
        key = {"PK": pk, "SK": "SNAP#" + snap["versionKey"]}
        self.query_pages = [(None, {"Items": [snap]*100, "LastEvaluatedKey": key}), (key, {"Items": [snap]})]
        code, data, _ = self.call(args=args)
        self.assertEqual(code, 200)
        first = data["inventoryHistory"]["EC2"]
        self.assertEqual(len(first["snapshots"]), 100)
        last = self.call(args={**args, "before": first["before"]})[1]["inventoryHistory"]["EC2"]
        self.assertFalse(last["truncated"])
        self.assertEqual(len(last["snapshots"]), 1)
        self.assertEqual(self.reads, [])

    def test_ten_refreshes_are_dynamo_only(self):
        self.snapshot("EC2", 5)
        records = [self.call(number) for number in range(1, 11)]
        self.assertEqual([code for code, _, _ in records], [200] * 10)
        self.assertEqual({row["gatewayRequestId"] for _, _, row in records}, {f"offline-{n}" for n in range(1, 11)})
        self.assertTrue(all(row["dynamoRead"] and row["costExplorerCalls"] == 0 for _, _, row in records))
        self.assertEqual(self.aws_services, ["dynamodb"])


class AwsCliRegression(unittest.TestCase):
    def test_successful_empty_api_result_is_an_empty_object(self):
        empty = SimpleNamespace(returncode=0, stdout="  \n", stderr="")
        populated = SimpleNamespace(returncode=0, stdout='{"Messages": []}\n', stderr="")
        with patch.object(verify_aws.subprocess, "run", side_effect=[empty, populated]):
            self.assertEqual(verify_aws.aws("dynamodb", "get-item"), {})
            self.assertEqual(verify_aws.aws("sqs", "receive-message"), {"Messages": []})


class ScheduledEvidenceRegression(unittest.TestCase):
    since = datetime(2026, 1, 1, tzinfo=UTC)

    @staticmethod
    def event(minute, event_id, failing=None, trigger="aws.events", hour=0):
        stamp = f"2026-01-01T{hour:02}:{minute:02}:00.000Z"
        return [{"kind": "inventory", "trigger": trigger, "region": "us-east-1", "id": event_id,
                 "service": service, "result": {"versionKey": f"{stamp}#{event_id}",
                                                 "outcome": "ERROR" if failing == service else "EMPTY"}}
                for service in verify_aws.SOURCES]

    def test_accepts_two_distinct_complete_events_and_ignores_manual(self):
        first = self.event(0, "one")
        second = self.event(15, "two")
        pair, passed = verify_aws.consecutive(second + first + first + self.event(20, "manual", trigger="manual"),
                                               self.since)
        self.assertTrue(passed)
        self.assertEqual([event_id for _, event_id, _ in pair], ["one", "two"])

    def test_rejects_bad_cadence_missing_service_or_failed_latest_event(self):
        first = self.event(0, "one")
        second = self.event(15, "two")
        for rows in (first + self.event(1, "too-soon"), first + second[:3],
                     first + second + self.event(30, "three", failing="eks"),
                     first + self.event(30, "skipped")):
            with self.subTest(rows=len(rows)):
                self.assertFalse(verify_aws.consecutive(rows, self.since)[1])

    def test_collects_matching_dynamo_and_api_evidence_for_both_events(self):
        rows = self.event(0, "one") + self.event(15, "two")
        snapshots = []
        stored = {}
        for row in rows:
            entry = row["result"]
            version = entry["versionKey"]
            stamp = version.split("#", 1)[0]
            entry["observedAt"] = stamp
            stored[version] = {name: {"S": entry[name]} for name in ("versionKey", "observedAt", "outcome")}
            if row["service"] == "ec2":
                snapshots.append({"scheduledAt": stamp, "observedAt": stamp})

        def get_item(*args):
            version = json.loads(args[-1])["SK"]["S"].removeprefix("SNAP#")
            return {"Item": stored[version]}

        payload = {"inventoryHistory": {service.upper(): {"snapshots": snapshots, "truncated": False}
                                         for service in verify_aws.SOURCES}}
        with (patch.object(verify_aws, "log_rows", return_value=rows),
              patch.object(verify_aws, "aws", side_effect=get_item),
              patch.object(verify_aws, "api", side_effect=lambda *args, **kwargs: ({"status": 200}, json.dumps(payload)))):
            args = ({"Inventory": "inventory", "Snapshots": "table"}, "test", ORIGIN, self.since, 0)
            self.assertTrue(verify_aws.scheduled(*args)["pass"])
            del snapshots[-1]
            mismatch = verify_aws.scheduled(*args)
            self.assertFalse(mismatch["pass"])
            self.assertFalse(mismatch["events"][1]["checks"]["eks"]["apiMatch"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
