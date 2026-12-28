"""Read snapshots and cost cache. This handler has no Cost Explorer client."""
import hashlib
import hmac
import time
import json
import os
import re
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

import boto3

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
REGION = os.environ.get("AWS_REGION", "us-east-1")
SOURCES = ("EC2", "RDS", "SAGEMAKER", "EKS")


def valid_day(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value or ""):
        raise ValueError()
    return date.fromisoformat(value)


def load(pk, sk):
    return TABLE.get_item(Key={"PK": pk, "SK": sk}, ConsistentRead=True).get("Item")


def response(code, data, origin):
    headers = {"Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store"}
    if origin == os.environ["UI_ORIGIN"]:
        headers["Access-Control-Allow-Origin"] = origin
    return {"statusCode": code, "headers": headers,
            "body": json.dumps(data, default=lambda x: str(x) if isinstance(x, Decimal) else None)}


def source_view(pk, hours):
    latest = load(pk, "LATEST")
    attempt = load(pk, "LAST_ATTEMPT")
    alert = load(pk, "ALERT#COUNT") if pk.startswith("INV#") else None
    view = {"status": "NO_DATA", "lastAttempt": attempt, "alert": alert}
    if latest:
        if pk.endswith("#EC2") and "details" in latest:
            view["instances"] = latest["details"]
        at = datetime.fromisoformat(latest["observedAt"].replace("Z", "+00:00"))
        newer_failure = attempt and attempt["versionKey"] > latest["versionKey"] and attempt["outcome"] in ("ERROR", "PARTIAL")
        view.update(data=latest["payload"], observedAt=latest["observedAt"],
                    status="STALE" if newer_failure or datetime.now(timezone.utc)-at > timedelta(hours=hours)
                    else latest["outcome"])
    elif attempt:
        view["status"] = attempt["outcome"]
    return view


def history_view(pk, start, end, newest=False, before=None):
    low = "SNAP#" + start.isoformat() + "T00:00:00.000Z"
    high = "SNAP#" + end.isoformat() + "T00:00:00.000Z"
    query = {"KeyConditionExpression": "PK = :pk AND SK BETWEEN :low AND :high",
             "ExpressionAttributeValues": {":pk": pk, ":low": low, ":high": high}}
    now = int(datetime.now(timezone.utc).timestamp())
    if newest:
        query["ScanIndexForward"] = False
    if before:
        query["ExclusiveStartKey"] = {"PK": pk, "SK": "SNAP#" + before}
    result = []
    limit = 100
    while len(result) < limit:
        page = TABLE.query(**query, Limit=limit - len(result))
        result.extend({"observedAt": x["observedAt"], "scheduledAt": x["versionKey"].split("#",1)[0],
                       "counts": x["payload"]} for x in page["Items"] if x.get("expiresAt", now+1) > now)
        cursor = page.get("LastEvaluatedKey")
        if not cursor:
            break
        query["ExclusiveStartKey"] = cursor
    result_view = {"snapshots": result, "truncated": bool(cursor)}
    if newest and cursor:
        result_view["before"] = cursor["SK"].removeprefix("SNAP#")
    return result_view


def handler(event, context):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    origin = headers.get("origin")
    auth = headers.get("authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else ""
    read = False

    def finish(code, payload):
        print(json.dumps({"kind": "dashboard_read", "requestId": context.aws_request_id,
                          "gatewayRequestId": event.get("requestContext", {}).get("requestId"),
                          "status": code, "dynamoRead": read, "costExplorerCalls": 0}))
        return response(code, payload, origin)

    if not token or time.time() >= int(os.environ.get("TOKEN_EXPIRES_AT", "0")) or not hmac.compare_digest(hashlib.sha256(token.encode()).hexdigest(), os.environ["TOKEN_HASH"]):
        return finish(401, {"error": "Unauthorized"})
    args = event.get("queryStringParameters") or {}
    try:
        start, end = valid_day(args.get("startDate")), valid_day(args.get("endDate"))
        if args.get("region") != REGION or not 0 < (end-start).days <= 31:
            raise ValueError()
        source, before = args.get("source"), args.get("before")
        if source is not None and (args.get("history") != "1" or source not in SOURCES):
            raise ValueError()
        if before is not None and not (
            source and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z#[\w-]{1,128}", before)
            and start <= valid_day(before[:10]) < end
        ):
            raise ValueError()
    except ValueError:
        return finish(400, {"error": "Invalid region or UTC date range (1–31 days)"})
    try:
        read = True
        if source:
            page = history_view(f"INV#{REGION}#{source}", start, end, newest=True, before=before)
            return finish(200, {"region": REGION, "inventoryHistory": {source: page}})
        inventory = {src: source_view(f"INV#{REGION}#{src}", 1) for src in SOURCES}
        periods = {}
        cursor = start.replace(day=1)
        while cursor < end:
            month = cursor.strftime("%Y-%m")
            result = source_view(f"COST#LAB_ACCOUNT#{month}", 48)
            cache = result.pop("data", {})
            rows = cache.get("days", [])
            if "monthUsd" in cache:
                result.update(monthUsd=cache["monthUsd"], thresholdUsd=cache["thresholdUsd"],
                              reached=cache["monthUsd"] >= cache["thresholdUsd"])
            result["days"] = [x for x in rows if start.isoformat() <= x["day"] < end.isoformat()]
            periods[month] = result
            cursor = (cursor + timedelta(days=32)).replace(day=1)
        payload = {"region": REGION, "inventory": inventory, "cost": periods, "costScope": "LAB_ACCOUNT"}
        if args.get("history") == "1":
            payload["inventoryHistory"] = {src: history_view(f"INV#{REGION}#{src}", start, end) for src in SOURCES}
        return finish(200, payload)
    except Exception as exc:
        print(json.dumps({"kind": "read_error", "type": type(exc).__name__}))
        return finish(503, {"error": "Snapshot store unavailable"})
