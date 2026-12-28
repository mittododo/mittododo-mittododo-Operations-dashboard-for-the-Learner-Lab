"""Offline tests. No AWS credentials, API traffic or messages."""
import base64
import gzip
import json
import os
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tuan_2"))


class Conditional(Exception):
    response = {"Error": {"Code": "ConditionalCheckFailedException"}}


with patch.dict(sys.modules, {"boto3": MagicMock(), "botocore.config": MagicMock(),
                              "botocore.exceptions": MagicMock(ClientError=Conditional)}), \
        patch.dict(os.environ, TABLE_NAME="mock", SNAPSHOTS="mock", AWS_REGION="us-east-1"):
    import collector
    import email_relay as relay


class Table:
    def __init__(self):
        self.rows = {}

    def put_item(self, Item, **options):
        key = Item["PK"], Item["SK"]
        existing = self.rows.get(key)
        if existing:
            now = options.get("ExpressionAttributeValues", {}).get(":now", 0)
            if "leaseUntil" not in existing or existing["leaseUntil"] >= now:
                raise Conditional()
        self.rows[key] = dict(Item)

    def get_item(self, Key, **kwargs):
        return {"Item": self.rows[(Key["PK"], Key["SK"])]}

    def update_item(self, Key, ExpressionAttributeValues, **kwargs):
        row = self.rows[Key["PK"], Key["SK"]]
        if row["leaseId"] != ExpressionAttributeValues[":id"]:
            raise Conditional()
        row.pop("leaseUntil")
        row["messageId"] = ExpressionAttributeValues[":mid"]


class Notifications(unittest.TestCase):
    pk = "COST#LAB_ACCOUNT#2026-12"
    vm = "INV#us-east-1#EC2"

    def setUp(self):
        self.table = Table()
        self.sns = MagicMock()
        self.sns.publish.return_value = {"MessageId": "offline"}
        for mock in (patch.object(collector, "TABLE", self.table), patch.object(relay, "TABLE", self.table),
                     patch.object(relay, "SNS", self.sns), patch.object(collector, "log"),
                     patch.dict(os.environ, AWS_REGION="us-east-1", COST_THRESHOLD_USD="10",
                                EMAIL_TOPIC="offline", INVENTORY_LOG="inv", COST_LOG="cost", THRESHOLD="1")):
            mock.start()
            self.addCleanup(mock.stop)

    def sample(self, amount, version="a", pk=None, unit="USD"):
        pk = pk or self.pk
        collector.cost_snapshot(pk, version, [{"amount": Decimal(amount), "unit": unit}])
        return {"kind": "cost_threshold", "pk": pk, "version": version}

    def test_below_threshold_and_unknown_unit(self):
        for evt in (self.sample("9.999999"), self.sample("120", "b", unit="VND")):
            relay.notify(evt, "cost")
        collector.log.assert_not_called()
        self.sns.publish.assert_not_called()

    def test_boundary_repeated_days_and_next_month(self):
        event = self.sample("10.00")
        collector.log.assert_called_once_with("cost_threshold", pk=self.pk, version="a")
        for evt in (event, event, self.sample("12", "b"), self.sample("11", "c", "COST#LAB_ACCOUNT#2027-01")):
            relay.notify(evt, "cost")
        self.assertEqual(self.sns.publish.call_count, 2)

    def test_retry_keeps_original_amount(self):
        self.sample("9")
        self.sample("11")
        collector.log.assert_not_called()

    def test_inventory_totals_and_independent_limits(self):
        data = [({"running":0},[]),{"available":1},{"endpoints":1,"notebooks":2},{"active":4}]
        with patch.object(collector,"collect",side_effect=data), patch.object(collector,"alert") as alert, patch.dict(
                os.environ,RESOURCE_THRESHOLD="1",RDS_THRESHOLD="2",SAGEMAKER_THRESHOLD="3",EKS_THRESHOLD="5"):
            collector.inventory({},MagicMock(aws_request_id="offline"))
            self.assertEqual([(c.args[0].split("#")[-1],*c.args[2:]) for c in alert.call_args_list],
                             [("EC2",0,1),("RDS",1,2),("SAGEMAKER",3,3),("EKS",4,5)])

    def test_three_sources_and_duplicate_delivery(self):
        for source, payload in [("RDS",{"available":2}),("EKS",{"active":2}),
                                 ("SAGEMAKER",{"endpoints":1,"notebooks":1})]:
            pk = "INV#us-east-1#"+source
            collector.save(pk,"a","OK",payload)
            event = dict(kind="alert_publish",pk=pk,version="a",threshold=2)
            with patch.dict(os.environ,{source+"_THRESHOLD":"2"}):
                relay.notify(dict(event,threshold=3),"inv")
                relay.notify(event,"inv")
                relay.notify(event,"inv")
            self.assertIn(source,self.sns.publish.call_args.kwargs["Subject"])
        self.assertEqual(self.sns.publish.call_count,3)

    def test_ec2_crossing_dispatch_and_test_isolation(self):
        collector.save(self.vm, "a", "OK", {"running": 1})
        event = {"kind": "alert_publish", "pk": self.vm, "version": "a"}
        relay.notify(event, "cost")
        relay.notify(dict(event, pk="TEST#mock"), "inv")
        self.sns.publish.assert_not_called()
        batch = {"messageType": "DATA_MESSAGE", "logGroup": "inv",
                 "logEvents": [{"message": json.dumps(event)}] * 2}
        relay.handler({"awslogs":{"data":base64.b64encode(gzip.compress(json.dumps(batch).encode()))}}, None)
        self.sns.publish.assert_called_once()

    def test_sns_failure_retries_after_lease(self):
        event = self.sample("11")
        self.sns.publish.side_effect = [RuntimeError("SNS"), {"MessageId":"retried"}]
        with patch.object(relay.time, "time", return_value=50):
            with self.assertRaises(RuntimeError):
                relay.notify(event, "cost")
            with self.assertRaises(RuntimeError):
                relay.notify(event, "cost")
        with patch.object(relay.time, "time", return_value=100):
            relay.notify(event, "cost")
        self.assertEqual(self.table.rows[self.pk, "EMAIL#MONTH"]["messageId"], "retried")

    def test_ec2_details_pages_duplicates_missing_tags_and_limit(self):
        client = MagicMock()
        def vm(i, state="running"):
            return {"InstanceId": f"i-{i}", "InstanceType": "t3.micro", "State":{"Name":state}}
        def page(items):
            return {"Reservations":[{"Instances":items}]}
        client.get_paginator.return_value.paginate.return_value = [
            page([vm(0), vm(0), vm("off","stopped"), dict(vm(1), Tags=[{"Key":"Name","Value":"lab"}])]),
            page([vm(i) for i in range(2, 105)])]
        counts, machines = collector.ec2_inventory(client)
        self.assertEqual((counts["running"],len(machines)),(105,100))
        self.assertEqual((machines[0]["name"],machines[1]["name"]), ("","lab"))

    def test_partial_cost_keeps_last_success(self):
        self.sample("9")
        with patch.object(collector, "reserve_cost", return_value=False):
            result = collector.cost({}, MagicMock(aws_request_id="case"))
        self.assertEqual(result["outcome"], "PARTIAL")
        self.assertEqual(self.table.rows[self.pk, "LATEST"]["payload"]["monthUsd"], Decimal("9"))
        collector.log.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
