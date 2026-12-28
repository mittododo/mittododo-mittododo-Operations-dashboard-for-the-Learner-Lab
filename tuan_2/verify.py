"""Run real AWS verification and write a sanitized JSON record."""
import json
import os
import pathlib
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from uuid import uuid4

UTC = timezone.utc
SERVICES = ("ec2", "rds", "sagemaker", "eks")
BUCKET = os.getenv("DASHBOARD_BUCKET","learner-lab-ops-dashboard-w1-2b7e1a")
ORIGIN = f"https://{BUCKET}.s3.us-east-1.amazonaws.com"
OUT = {v["OutputKey"]: v["OutputValue"] for v in json.loads(pathlib.Path("stack-outputs.json").read_text())}
TOKEN = pathlib.Path(".demo-token").read_text().strip()


def cmd(*args):
    p = subprocess.run(["aws", "--region", "us-east-1", *args], capture_output=True, text=True)
    if p.returncode:
        code = re.search(r"\(([A-Za-z][A-Za-z0-9]+)\)", p.stderr)
        raise RuntimeError(code.group(1) if code else f"aws CLI failed ({p.returncode})")
    return p.stdout


def request(url, method="GET", **headers):
    start = time.perf_counter()
    try:
        response = urllib.request.urlopen(urllib.request.Request(url, method=method, headers=headers), timeout=15)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        body = response.read()
        return {"status": response.status, "elapsedMs": round((time.perf_counter()-start)*1000, 1),
                "id": response.headers.get("x-amzn-RequestId"),
                "cors": response.headers.get("Access-Control-Allow-Origin"),
                "contentType": response.headers.get("Content-Type")}, body


def logs(function, start, end, pattern):
    page = cmd("logs", "filter-log-events", "--log-group-name", "/aws/lambda/"+function,
               "--start-time", str(start), "--end-time", str(end), "--filter-pattern", pattern,
               "--query", "events[].message", "--output", "json")
    result = []
    for message in json.loads(page):
        try:
            result.append(json.loads(message))
        except ValueError:
            continue
    return result


def invoke(name, payload):
    args = ("lambda", "invoke", "--function-name", OUT[name], "--cli-binary-format", "raw-in-base64-out",
            "--payload", json.dumps(payload), "invoke-"+name+".json")
    meta = json.loads(cmd(*args))
    if "FunctionError" in meta:
        detail = json.loads(pathlib.Path(args[-1]).read_text())
        raise RuntimeError("Lambda returned "+str(detail.get("errorType", "FunctionError")))
    return json.loads(pathlib.Path(args[-1]).read_text())


def now_ms():
    return time.time_ns() // 1_000_000


def collect_evidence():
    evidence = {"startUtc": datetime.now(UTC).isoformat(), "simulatedAlertInputs": True}
    path = pathlib.Path("week2-evidence.json")

    def run(key, operation):
        try:
            evidence[key] = operation()
        except Exception as exc:
            evidence[key] = {"error": str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__}
        print(key, json.dumps(evidence[key], default=str), flush=True)
        path.write_text(json.dumps(evidence, indent=2)+"\n")

    # Read results for four inventory services with the deployed role.
    def inventory():
        result = invoke("Inventory", {})
        return {k: {field: v[field] for field in ("observedAt", "outcome", "errorCode", "counts") if field in v}
                for k,v in result.items()}

    run("inventory", inventory)
    run("costAttempt", lambda: {k: v for k,v in invoke("Cost", {}).items() if k in ("outcome","errorCode","observedAt")})
    today = datetime.now(UTC).date()
    args = urllib.parse.urlencode({"region":"us-east-1","startDate":(today-timedelta(days=1)).isoformat(),"endDate":today.isoformat()})
    url = OUT["ApiUrl"]+"?"+args
    auth = {"Authorization":"Bearer "+TOKEN, "Origin":ORIGIN}

    def api_cases():
        return {
            "missingParam": request(OUT["ApiUrl"]+"?region=us-east-1", **auth)[0],
            "badRegion": request(url.replace("us-east-1&","us-west-2&"), **auth)[0],
            "missingToken": request(url, Origin=ORIGIN)[0],
            "badToken": request(url, Authorization="Bearer invalid", Origin=ORIGIN)[0],
            "valid": request(url, **auth)[0],
            "otherOrigin": request(url, Authorization=auth["Authorization"], Origin="https://example.invalid")[0],
            "preflight": request(url,"OPTIONS",Origin=ORIGIN, **{"Access-Control-Request-Method":"GET",
                "Access-Control-Request-Headers":"authorization"})[0],
        }
    run("rest", api_cases)

    def s3():
        target = "s3://"+BUCKET+"/dashboard/index.html"
        signed = cmd("s3","presign",target,"--expires-in","3").strip()
        public = signed.split("?",1)[0]
        accessible, html = request(signed)
        unsigned, _ = request(public)
        time.sleep(5)
        expired, _ = request(signed)
        return {"presigned":accessible, "unsigned":unsigned, "expired":expired,
                "apiEndpointInHtml":OUT["ApiUrl"].encode() in html}
    run("s3", s3)

    def sns():
        test_run = uuid4().hex
        sequence = [0, 1, 2, 0, 1]
        transitions = invoke("Inventory", {"alertTest": sequence, "id": test_run})
        flags = [value["published"] for value in transitions]
        expected = {1, 4}
        deliveries = {}
        received = 0
        for _ in range(5):
            batch = json.loads(cmd("sqs", "receive-message", "--queue-url", OUT["VerificationQueue"],
                                   "--wait-time-seconds", "2", "--max-number-of-messages", "10"))
            for message in batch.get("Messages", []):
                body = json.loads(message["Body"])
                parts = body.get("versionKey", "").split("#")
                if len(parts) != 3 or parts[1] != test_run or not body.get("pk", "").startswith("TEST#"):
                    continue
                received += 1
                position = int(parts[2])
                deliveries[position] = {key: body[key] for key in ("count", "threshold", "versionKey")}
                cmd("sqs", "delete-message", "--queue-url", OUT["VerificationQueue"],
                    "--receipt-handle", message["ReceiptHandle"])
            if expected <= deliveries.keys():
                break
        matched = (flags == [False, True, False, False, True]
                   and received == 2 and deliveries.keys() == expected
                   and all(deliveries[index]["count"] == sequence[index]
                           and deliveries[index]["threshold"] == 1 for index in expected))
        return {"testRunId": test_run, "input": sequence, "publishFlags": flags,
                "deliveries": [deliveries[i] for i in sorted(deliveries)], "matched": matched}
    run("sns", sns)

    def refresh():
        start = now_ms()
        calls = [dict(n=i+1, at=datetime.now(UTC).isoformat(), **request(url,**auth)[0]) for i in range(10)]
        end = now_ms()
        request_ids = {c["id"] for c in calls}
        reader_matches, cost_matches = [], []
        for _ in range(9):
            time.sleep(5)
            reader_out = logs(OUT["Reader"], start-1000, end+3000, '"dashboard_read"')
            reader_matches = [x for x in reader_out if x.get("gatewayRequestId") in request_ids]
            cost_matches = logs(OUT["Cost"], start, end, '"cost_explorer_call"')
            if len({x["gatewayRequestId"] for x in reader_matches}) == 10:
                break
        matched_ids = {log["gatewayRequestId"] for log in reader_matches}
        passed = (len(request_ids) == len(reader_matches) == 10 and None not in request_ids
                  and request_ids == matched_ids and all(call["status"] == 200 for call in calls)
                  and all(log["status"] == 200 and log["dynamoRead"]
                          and log["costExplorerCalls"] == 0 for log in reader_matches)
                  and not cost_matches)
        return {"startMs": start, "endMs": end, "requests": calls, "readerLogs": reader_matches,
                "costLogsWithinWindow": cost_matches, "pass": passed}
    run("refresh10", refresh)

    def scheduled():
        # Search past one full 15-minute interval and group only by the real event ID.
        for attempt in range(4):
            if attempt:
                time.sleep(5)
            recent = logs(OUT["Inventory"], now_ms() - 30 * 60_000, now_ms() + 1000,
                          '"inventory" "aws.events"')
            by_event = {}
            for row in reversed(recent):
                if row.get("trigger") == "aws.events" and row["result"]["outcome"] in ("OK", "EMPTY"):
                    by_event.setdefault(row["id"], {})[row["service"]] = row
            for event_id, services in by_event.items():
                if not set(SERVICES) <= services.keys():
                    continue
                proof = []
                for service in SERVICES:
                    version = services[service]["result"]["versionKey"]
                    key = {"PK": {"S": "INV#us-east-1#" + service.upper()},
                           "SK": {"S": "SNAP#" + version}}
                    item = json.loads(cmd("dynamodb", "get-item", "--table-name", OUT["Snapshots"],
                                          "--consistent-read", "--key", json.dumps(key))).get("Item", {})
                    proof.append({"service": service, "snapshotFound": bool(item),
                                  "scheduledUtc": version.split("#", 1)[0],
                                  "observedUtc": item.get("observedAt", {}).get("S")})
                if all(row["snapshotFound"] for row in proof):
                    return {"eventId": event_id, "trigger": "aws.events", "snapshots": proof, "pass": True}
        return {"pass": False, "reason": "No complete scheduled event with all four snapshots"}
    run("scheduled", scheduled)

    def history():
        scheduled_run = evidence["scheduled"]
        if not scheduled_run.get("pass"):
            return {"pass": False, "reason": "No complete scheduled snapshot to check"}
        expected = {item["service"].upper(): item for item in scheduled_run["snapshots"]}
        days = [datetime.fromisoformat(item["scheduledUtc"].replace("Z", "+00:00")).date()
                for item in expected.values()]
        start = min(days)
        end = max(days) + timedelta(days=1)
        query = urllib.parse.urlencode({"region": "us-east-1", "startDate": start.isoformat(),
                                       "endDate": end.isoformat(), "history": 1})
        result, body = request(OUT["ApiUrl"] + "?" + query, **auth)
        payload = json.loads(body) if result["status"] == 200 else {}
        history_sources = payload.get("inventoryHistory", {})
        sources = {}
        for service, item in expected.items():
            record = history_sources.get(service, {})
            snapshots = record.get("snapshots", [])
            matched = any(row["scheduledAt"] == item["scheduledUtc"]
                          and row["observedAt"] == item["observedUtc"] for row in snapshots)
            sources[service] = {"snapshots": len(snapshots), "truncated": record.get("truncated"),
                                "matchedExpected": matched, "expected": item}
        passed = result["status"] == 200 and all(row["matchedExpected"] for row in sources.values())
        return {**result, "startDate": start.isoformat(), "endDateExclusive": end.isoformat(),
                "sources": sources, "pass": passed}
    run("history", history)

    def rule_configuration():
        return {key: json.loads(cmd("events", "describe-rule", "--name", OUT[key],
                                    "--query", "{state:State,expression:ScheduleExpression}", "--output", "json"))
                for key in ("InventoryRule", "CostRule")}
    run("ruleConfiguration", rule_configuration)


if __name__ == "__main__":
    collect_evidence()
