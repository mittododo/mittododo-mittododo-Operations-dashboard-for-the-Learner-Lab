"""Collect Week 3 evidence against the deployed Week 2 stack from CloudShell."""
import argparse
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

UTC = timezone.utc
REGION = "us-east-1"
SOURCES = ("ec2", "rds", "sagemaker", "eks")
FUNCTIONS = ("Inventory", "Cost", "Reader")
S3_FLAGS = ("BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets")


def now():
    return datetime.now(UTC)


def millis(moment):
    return int(moment.timestamp() * 1000)


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def aws(*args, as_json=True):
    output = subprocess.run(
        ["aws", "--region", REGION, "--no-cli-pager", *args, *(["--output", "json"] if as_json else [])],
        capture_output=True, text=True, timeout=90, env={**os.environ, "AWS_MAX_ATTEMPTS": "2"},
    )
    if output.returncode:
        code = re.search(r"\(([A-Za-z][A-Za-z0-9]+)\)", output.stderr)
        if code:
            raise RuntimeError(code.group(1))
        if "Unable to locate credentials" in output.stderr:
            raise RuntimeError("MissingAwsCredentials")
        raise RuntimeError(f"AwsCliExit{output.returncode}")
    stdout = output.stdout.strip()
    if not as_json:
        return stdout
    # The CLI can exit successfully with empty stdout for an empty DynamoDB or SQS result.
    return json.loads(stdout) if stdout else {}


def get(url, headers=None):
    started = time.perf_counter()
    try:
        reply = urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=20)
    except urllib.error.HTTPError as error:
        reply = error
    with reply:
        return {
            "status": reply.status,
            "requestId": reply.headers.get("x-amzn-RequestId"),
            "elapsedMs": round((time.perf_counter() - started) * 1000, 1),
        }, reply.read()


def api(outputs, token, origin, start, end, *, history=False):
    query = {"region": REGION, "startDate": start.isoformat(), "endDate": end.isoformat()}
    if history:
        query["history"] = 1
    return get(outputs["ApiUrl"] + "?" + urllib.parse.urlencode(query),
               {"Authorization": "Bearer " + token, "Origin": origin})


def log_rows(function, start, end, pattern):
    result = aws("logs", "filter-log-events", "--log-group-name", "/aws/lambda/" + function,
                 "--start-time", str(millis(start)), "--end-time", str(millis(end)),
                 "--filter-pattern", pattern, "--query", "events[].message")
    rows = []
    for message in result:
        try:
            value = json.loads(message)
        except ValueError:
            continue
        if isinstance(value, dict):
            rows.append(value)
    return rows


def rules(outputs):
    return {
        key: aws("events", "describe-rule", "--name", outputs[key],
                 "--query", "{state:State,expression:ScheduleExpression}")
        for key in ("InventoryRule", "CostRule")
    }


def consecutive(rows, since):
    # Keep failed/incomplete events in the chronology, so they cannot be skipped.
    grouped = {}
    for row in rows:
        result = row.get("result", {})
        if row.get("kind") != "inventory" or row.get("trigger") != "aws.events" or row.get("region") != REGION:
            continue
        service, event_id = row.get("service"), row.get("id")
        version = result.get("versionKey", "")
        stamp, _, version_id = version.partition("#")
        if service not in SOURCES or not event_id or version_id != event_id or not stamp:
            continue
        scheduled = parse_time(stamp)
        if scheduled < since:
            continue
        entry = grouped.setdefault((scheduled, event_id), {})
        if service not in entry or result.get("outcome") in ("OK", "EMPTY"):
            entry[service] = result

    ordered = sorted((scheduled, event_id, entries) for (scheduled, event_id), entries in grouped.items())
    latest = ordered[-2:]
    if len(latest) < 2:
        return latest, False
    first, second = latest
    delta = (second[0] - first[0]).total_seconds()
    complete = all(set(items) == set(SOURCES) and
                   all(item["outcome"] in ("OK", "EMPTY") for item in items.values())
                   for _, _, items in latest)
    return latest, first[1] != second[1] and 840 <= delta <= 960 and complete


def scheduled(outputs, token, origin, since, wait_minutes):
    deadline = time.monotonic() + wait_minutes * 60
    while True:
        rows = log_rows(outputs["Inventory"], since, now() + timedelta(seconds=1), '"inventory" "aws.events"')
        pair, complete = consecutive(rows, since)
        if complete or time.monotonic() >= deadline:
            break
        time.sleep(min(30, max(0, deadline - time.monotonic())))
    evidence = {
        "events": [{"scheduledUtc": stamp.isoformat(), "eventId": event_id,
                    "outcomes": {service: items.get(service, {}).get("outcome", "MISSING")
                                 for service in SOURCES}} for stamp, event_id, items in pair],
        "pass": False,
    }
    if len(pair) == 2:
        evidence["intervalSeconds"] = (pair[1][0] - pair[0][0]).total_seconds()
    if not complete:
        evidence["reason"] = "NeedTwoConsecutiveComplete15MinuteEvents"
        return evidence

    history_by_day = {}
    for day in sorted({stamp.date() for stamp, _, _ in pair}):
        status, body = api(outputs, token, origin, day, day + timedelta(days=1), history=True)
        data = json.loads(body).get("inventoryHistory", {}) if status["status"] == 200 else {}
        history_by_day[day] = (status, data)

    for recorded, (scheduled_time, _, items) in zip(evidence["events"], pair):
        status, history = history_by_day[scheduled_time.date()]
        recorded["api"] = status
        checks = {}
        for service, logged in items.items():
            version = logged["versionKey"]
            stamp = version.split("#", 1)[0]
            key = {"PK": {"S": f"INV#{REGION}#{service.upper()}"}, "SK": {"S": "SNAP#" + version}}
            item = aws("dynamodb", "get-item", "--table-name", outputs["Snapshots"],
                       "--consistent-read", "--key", json.dumps(key)).get("Item", {})
            observed = item.get("observedAt", {}).get("S")
            verified_item = bool(observed and observed == logged.get("observedAt") and
                                 item.get("versionKey", {}).get("S") == version and
                                 item.get("outcome", {}).get("S") == logged["outcome"])
            source = history.get(service.upper(), {})
            found_in_api = any(row.get("scheduledAt") == stamp and row.get("observedAt") == observed
                               for row in source.get("snapshots", [])) if observed else False
            checks[service] = {"observedUtc": observed, "dynamoMatch": verified_item,
                               "apiMatch": found_in_api, "apiTruncated": source.get("truncated")}
        recorded["checks"] = checks
    evidence["pass"] = all(
        event["api"]["status"] == 200 and all(
            proof["dynamoMatch"] and proof["apiMatch"] for proof in event["checks"].values())
        for event in evidence["events"]
    )
    return evidence


def monitoring(outputs, since):
    end = now()
    metrics = {}
    for function in FUNCTIONS:
        dimensions = ["--dimensions", "Name=FunctionName,Value=" + outputs[function]]
        period = 300
        by_metric = {}
        for metric, stats in (("Invocations", ["Sum"]), ("Errors", ["Sum"]), ("Duration", ["SampleCount", "Average", "Maximum"])):
            data = aws("cloudwatch", "get-metric-statistics", "--namespace", "AWS/Lambda",
                       "--metric-name", metric, *dimensions, "--start-time", since.isoformat(),
                       "--end-time", end.isoformat(), "--period", str(period), "--statistics", *stats)
            by_metric[metric] = sorted(data["Datapoints"], key=lambda point: point["Timestamp"])
        metrics[function] = by_metric

    inventory = log_rows(outputs["Inventory"], since, end, '"inventory"')
    cost = log_rows(outputs["Cost"], since, end, '"cost_explorer_error"')
    handled = [
        {"eventId": row.get("id"), "service": row.get("service"), "outcome": row["result"]["outcome"],
         "errorCode": row["result"].get("errorCode")}
        for row in inventory if row.get("result", {}).get("outcome") in ("ERROR", "PARTIAL")
    ]
    return {"fromUtc": since.isoformat(), "toUtc": end.isoformat(), "periodSeconds": 300,
            "metrics": metrics, "handledInventoryIssues": handled,
            "costErrorCodes": [row.get("code") for row in cost],
            "functionsWithoutInvocations": [
                key for key, value in metrics.items() if not value["Invocations"]
            ]}


def cost_budget(outputs, config):
    today = now().date()
    counters = {}
    for offset in (1, 0):
        day = (today - timedelta(days=offset)).isoformat()
        key = {"PK": {"S": "COST#BUDGET"}, "SK": {"S": day}}
        item = aws("dynamodb", "get-item", "--table-name", outputs["Snapshots"],
                   "--consistent-read", "--key", json.dumps(key)).get("Item", {})
        counter = item.get("calls", {}).get("N")
        counters[day] = int(counter) if counter is not None else None
    expected_rule = {"state": "ENABLED", "expression": "cron(30 1 * * ? *)"}
    return {"requestsReservedByUtcDay": counters, "dailyLimit": 3,
            "pass": config.get("CostRule") == expected_rule
            and all(value is None or 0 <= value <= 3 for value in counters.values())}


def refresh(outputs, token, origin):
    started = now()
    today = started.date()
    calls = [api(outputs, token, origin, today - timedelta(days=1), today + timedelta(days=1))[0]
             for _ in range(10)]
    finished = now()
    rejected, _ = api(outputs, "week3-invalid-token", origin, today - timedelta(days=1), today + timedelta(days=1))
    ids = {call["requestId"] for call in calls}
    for attempt in range(12):
        reader = log_rows(outputs["Reader"], started - timedelta(seconds=1),
                          finished + timedelta(seconds=5), '"dashboard_read"')
        matches = [row for row in reader if row.get("gatewayRequestId") in ids]
        if len({row.get("gatewayRequestId") for row in matches}) >= 10 or attempt == 11:
            break
        time.sleep(5)
    cost = log_rows(outputs["Cost"], started, finished, '"cost_explorer_call"')
    return {"startUtc": started.isoformat(), "endUtc": finished.isoformat(), "requests": calls,
            "badToken": rejected, "matchedReaderLogCount": len(matches),
            "readerRequestIds": [row.get("gatewayRequestId") for row in matches],
            "costLogCountDuringMeasurement": len(cost), "pass": (
                rejected["status"] == 401 and len(ids) == len(matches) == 10 and None not in ids
                and {row.get("gatewayRequestId") for row in matches} == ids
                and all(call["status"] == 200 for call in calls)
                and all(row.get("status") == 200 and row.get("dynamoRead") is True
                        and row.get("costExplorerCalls") == 0 for row in matches)
                and all(row.get("source") == "aws.events" for row in cost)
            )}


def s3(bucket):
    blocks = aws("s3api", "get-public-access-block", "--bucket", bucket)["PublicAccessBlockConfiguration"]
    url = aws("s3", "presign", f"s3://{bucket}/dashboard/index.html", "--expires-in", "12", as_json=False)
    signed, body = get(url)
    unsigned, _ = get(url.split("?", 1)[0])
    time.sleep(14)
    expired, _ = get(url)
    return {"blockPublicAccess": {key: blocks.get(key) for key in S3_FLAGS},
            "signed": signed, "unsigned": unsigned, "expired": expired,
            "pass": all(blocks.get(key) is True for key in S3_FLAGS)
            and (signed["status"], unsigned["status"], expired["status"]) == (200, 403, 403)
            and b"<html" in body.lower()}


def sns(outputs):
    run_id = uuid4().hex
    sequence = [0, 1, 2, 0, 1]
    with tempfile.TemporaryDirectory() as folder:
        response = Path(folder) / "alert.json"
        meta = aws("lambda", "invoke", "--function-name", outputs["Inventory"],
                   "--cli-binary-format", "raw-in-base64-out", "--payload",
                   json.dumps({"alertTest": sequence, "id": run_id}), str(response))
        if meta.get("FunctionError"):
            raise RuntimeError("AlertTestFunctionError")
        flags = [row["published"] for row in json.loads(response.read_text(encoding="utf-8"))]

    received = []
    queue = outputs["VerificationQueue"]
    for _ in range(6):
        batch = aws("sqs", "receive-message", "--queue-url", queue, "--wait-time-seconds", "3",
                    "--max-number-of-messages", "10", "--visibility-timeout", "5")
        for msg in batch.get("Messages", []):
            body = json.loads(msg["Body"])
            parts = body.get("versionKey", "").split("#")
            if not body.get("pk", "").startswith("TEST#") or len(parts) != 3 or parts[1] != run_id:
                continue
            received.append({"position": int(parts[2]), "count": body["count"], "threshold": body["threshold"]})
            aws("sqs", "delete-message", "--queue-url", queue, "--receipt-handle", msg["ReceiptHandle"],
                as_json=False)
    received.sort(key=lambda row: row["position"])
    expected = [{"position": index, "count": 1, "threshold": 1} for index in (1, 4)]
    return {"inputMode": "simulated", "runId": run_id, "sequence": sequence, "flags": flags, "received": received,
            "pass": flags == [False, True, False, False, True] and received == expected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stack", default="learner-lab-ops-week2")
    parser.add_argument("--bucket", default="learner-lab-ops-dashboard-w1-2b7e1a")
    parser.add_argument("--token-file", type=Path, required=True)
    parser.add_argument("--since", required=True, help="UTC start after verifying rate(15 minutes), e.g. 2026-01-01T00:00:00Z")
    parser.add_argument("--wait-minutes", type=int, choices=range(36), metavar="0–35", default=0)
    parser.add_argument("--sns", action="store_true", help="Invoke isolated SNS smoke test against the verification queue")
    parser.add_argument("--output", type=Path, default=Path("week3-aws.json"))
    args = parser.parse_args()
    try:
        since = parse_time(args.since)
    except ValueError:
        parser.error("--since must be ISO 8601 with UTC offset")
    if since.utcoffset() != timedelta(0) or not now() - timedelta(hours=20) <= since <= now():
        parser.error("--since must be UTC within the last 20 hours")
    token = args.token_file.read_text(encoding="utf-8").strip()
    if not token:
        parser.error("--token-file is empty")

    record = {"mode": "AWS Learner Lab", "region": REGION, "startUtc": now().isoformat()}
    def save():
        args.output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    def run(label, operation):
        try:
            record[label] = operation()
        except (OSError, RuntimeError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
            record[label] = {"error": str(exc) if type(exc) is RuntimeError else type(exc).__name__}
        save()
        print(label, "recorded", flush=True)
        return record[label]

    def connectivity():
        aws("sts", "get-caller-identity", "--query", "Account")
        result = aws("cloudformation", "describe-stacks", "--stack-name", args.stack, "--query", "Stacks[0].Outputs")
        outputs.update({item["OutputKey"]: item["OutputValue"] for item in result})
        return {"pass": True}
    outputs = {}
    if not run("connectivity", connectivity).get("pass"):
        return 1

    origin = f"https://{args.bucket}.s3.{REGION}.amazonaws.com"
    config = run("rules", lambda: rules(outputs))
    if config.get("InventoryRule") == {"state": "ENABLED", "expression": "rate(15 minutes)"}:
        run("scheduled", lambda: scheduled(outputs, token, origin, since, args.wait_minutes))
    else:
        run("scheduled", lambda: {"pass": False, "reason": "Inventory15MinuteRuleNotVerified"})
    run("refresh", lambda: refresh(outputs, token, origin))
    run("s3", lambda: s3(args.bucket))
    if args.sns:
        run("sns", lambda: sns(outputs))
    run("costBudget", lambda: cost_budget(outputs, config))
    run("monitoring", lambda: monitoring(outputs, now() - timedelta(hours=24)))
    record["endUtc"] = now().isoformat()
    save()
    checks = ["scheduled", "refresh", "s3", "costBudget"] + (["sns"] if args.sns else [])
    return int(not all(record[key].get("pass") for key in checks)
               or bool(record["monitoring"].get("error"))
               or bool(record["monitoring"].get("functionsWithoutInvocations")))


if __name__ == "__main__":
    raise SystemExit(main())
