"""Scheduled inventory and cost collectors for the Learner Lab dashboard."""
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

UTC = timezone.utc
REGION = os.environ.get("AWS_REGION", "us-east-1")
TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])
SOURCES = ("ec2", "rds", "sagemaker", "eks")
CONDITIONAL = "ConditionalCheckFailedException"


def log(kind, **data):
    print(json.dumps({"kind": kind, **data}, default=str, separators=(",", ":")))


def timestamp(now=None):
    return (now or datetime.now(UTC)).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def version(event, context):
    scheduled = event.get("time")
    when = datetime.fromisoformat(scheduled.replace("Z", "+00:00")) if scheduled else datetime.now(UTC)
    return timestamp(when.astimezone(UTC)) + "#" + event.get("id", context.aws_request_id)


def conditional_put(item, **kwargs):
    try:
        TABLE.put_item(Item=item, **kwargs)
        return True
    except ClientError as exc:
        if exc.response["Error"]["Code"] != CONDITIONAL:
            raise
        return False


def save(pk, run, outcome, values=None, code=None, *, details=None):
    now = timestamp()
    key = {"PK": pk, "versionKey": run, "observedAt": now}
    if values is not None:
        snap = {**key, "SK": "SNAP#" + run, "payload": values, "outcome": outcome,
                "expiresAt": int((datetime.now(UTC) + timedelta(days=30)).timestamp())}
        if details is not None:
            snap["details"] = details
        if not conditional_put(snap, ConditionExpression="attribute_not_exists(PK)"):
            snap = TABLE.get_item(Key={"PK": pk, "SK": snap["SK"]}, ConsistentRead=True)["Item"]
            # A retried event must use the original snapshot for alerts as well.
            values.clear()
            values.update(snap["payload"])
        last = {k: v for k, v in snap.items() if k != "expiresAt"}
        last["SK"] = "LATEST"
        conditional_put(last, ConditionExpression="attribute_not_exists(versionKey) OR versionKey < :v",
                        ExpressionAttributeValues={":v": run})
        now, outcome = snap["observedAt"], snap["outcome"]
    attempt = {**key, "SK": "LAST_ATTEMPT", "observedAt": now, "outcome": outcome}
    if code:
        attempt["errorCode"] = code
    condition = "attribute_not_exists(versionKey) OR versionKey < :v"
    names = {"#o": "outcome"}
    params = {":v": run}
    if values is not None:
        condition += " OR (versionKey = :v AND #o IN (:error, :partial))"
        params.update({":error": "ERROR", ":partial": "PARTIAL"})
    opts = {"ExpressionAttributeNames": names} if values is not None else {}
    conditional_put(attempt, ConditionExpression=condition, ExpressionAttributeValues=params, **opts)
    return attempt


def ec2_inventory(client):
    instances = {}
    seen = set()
    for page in client.get_paginator("describe_instances").paginate():
        for reservation in page["Reservations"]:
            for vm in reservation["Instances"]:
                if vm["State"]["Name"] != "running":
                    continue
                identifier = vm["InstanceId"]
                seen.add(identifier)
                # Bound item size even with long UTF-8 tags. Keep the exact total.
                if len(instances) < 100:
                    name = next((tag["Value"] for tag in vm.get("Tags", [])
                                 if tag["Key"] == "Name"), "")
                    instances[identifier] = {"id": identifier, "name": name,
                                             "type": vm["InstanceType"]}
    return {"running": len(seen)}, [instances[k] for k in sorted(instances)]


def collect(service):
    client = boto3.client(service, region_name=REGION)
    if service == "ec2":
        return ec2_inventory(client)
    if service == "rds":
        return {"available": sum(x["DBInstanceStatus"] == "available"
                                for p in client.get_paginator("describe_db_instances").paginate()
                                for x in p["DBInstances"])}
    if service == "sagemaker":
        return {name: sum(x[status] == "InService" for p in client.get_paginator(op).paginate()
                          for x in p[key])
                for name, op, key, status in (
                    ("endpoints", "list_endpoints", "Endpoints", "EndpointStatus"),
                    ("notebooks", "list_notebook_instances", "NotebookInstances", "NotebookInstanceStatus"))}
    return {"active": sum(client.describe_cluster(name=n)["cluster"]["status"] == "ACTIVE"
                          for p in client.get_paginator("list_clusters").paginate() for n in p["clusters"])}


def alert(pk, run, count, threshold):
    key = {"PK": pk, "SK": "ALERT#COUNT"}
    state = TABLE.get_item(Key=key, ConsistentRead=True).get("Item")
    if state and state["versionKey"] >= run:
        return {"published": False, "reason": "duplicate_or_older"}
    above = count >= threshold
    crossing = state is not None and not state["aboveThreshold"] and above
    if crossing:
        # Publish before advancing state. FIFO deduplicates a retried publication by version.
        ident = hashlib.sha256((pk + run).encode()).hexdigest()
        msg = boto3.client("sns").publish(
            TopicArn=os.environ["TOPIC_ARN"], MessageGroupId=pk.replace("#", "-"),
            MessageDeduplicationId=ident,
            Message=json.dumps({"pk": pk, "versionKey": run, "count": count, "threshold": threshold}))
        log("alert_publish", pk=pk, version=run, threshold=threshold, messageId=msg["MessageId"])
    conditional_put({**key, "versionKey": run, "aboveThreshold": above, "count": count, "threshold": threshold},
                    ConditionExpression="attribute_not_exists(versionKey) OR versionKey < :v",
                    ExpressionAttributeValues={":v": run})
    return {"published": crossing, "aboveThreshold": above}


def inventory(event, context):
    run = version(event, context)
    if "alertTest" in event:
        case = event["alertTest"]
        return [alert("TEST#" + context.aws_request_id, f"{run}#{i:02}", count, 1)
                for i, count in enumerate(case)]
    results = {}
    for service in SOURCES:
        pk = f"INV#{REGION}#{service.upper()}"
        try:
            result = collect(service)
            counts, details = result if service == "ec2" else (result, None)
        except ClientError as exc:
            results[service] = save(pk, run, "ERROR", code=exc.response["Error"]["Code"])
        else:
            results[service] = save(pk, run, "OK" if any(counts.values()) else "EMPTY",
                                    counts, details=details)
            results[service]["counts"] = counts
            key = "RESOURCE_THRESHOLD" if service == "ec2" else service.upper() + "_THRESHOLD"
            alert(pk, run, sum(counts.values()), int(os.environ.get(key, "1")))
        log("inventory", trigger=event.get("source", "manual"), id=event.get("id", context.aws_request_id),
            service=service, region=REGION, result=results[service])
    return results


def reserve_cost(day):
    try:
        TABLE.update_item(Key={"PK": "COST#BUDGET", "SK": day},
                          UpdateExpression="SET expiresAt = :ttl ADD calls :one",
                          ConditionExpression="attribute_not_exists(calls) OR calls < :limit",
                          ExpressionAttributeValues={":one": 1, ":limit": 3,
                              ":ttl": int((datetime.now(UTC) + timedelta(days=30)).timestamp())})
        return True
    except ClientError as exc:
        if exc.response["Error"]["Code"] != CONDITIONAL:
            raise
        return False


def cost_snapshot(pk, run, rows):
    payload = {"days": rows}
    threshold = Decimal(os.environ.get("COST_THRESHOLD_USD", "10"))
    if rows and all(row["unit"] == "USD" for row in rows):
        payload["monthUsd"] = sum(row["amount"] for row in rows)
        payload["thresholdUsd"] = threshold
    attempt = save(pk, run, "OK" if rows else "EMPTY", payload)
    if "monthUsd" in payload and payload["monthUsd"] >= payload["thresholdUsd"]:
        # The relay deduplicates repeated days above the limit by billing month.
        log("cost_threshold", pk=pk, version=run)
    return attempt


def cost(event, context):
    now = datetime.now(UTC).date()
    run = version(event, context)
    pk = "COST#LAB_ACCOUNT#" + now.strftime("%Y-%m")
    params = {"TimePeriod": {"Start": now.replace(day=1).isoformat(), "End": (now + timedelta(days=1)).isoformat()},
              "Granularity": "DAILY", "Metrics": ["UnblendedCost"]}
    client = boto3.client("ce", region_name="us-east-1", config=Config(retries={"total_max_attempts": 1}))
    rows = []
    while True:
        if not reserve_cost(now.isoformat()):
            return save(pk, run, "PARTIAL", code="DailyCallLimit")
        log("cost_explorer_call", event=event.get("id", context.aws_request_id),
            page=2 if "NextPageToken" in params else 1, source=event.get("source", "manual"))
        try:
            reply = client.get_cost_and_usage(**params)
        except ClientError as exc:
            code = exc.response["Error"]["Code"]
            log("cost_explorer_error", code=code)
            return save(pk, run, "PARTIAL" if rows else "ERROR", code=code)
        for entry in reply.get("ResultsByTime", []):
            total = entry["Total"]["UnblendedCost"]
            rows.append({"day": entry["TimePeriod"]["Start"], "amount": Decimal(total["Amount"]),
                         "unit": total["Unit"], "estimated": entry["Estimated"]})
        if not reply.get("NextPageToken"):
            result = cost_snapshot(pk, run, rows)
            log("cost_complete", trigger=event.get("source", "manual"), result=result)
            return result
        params["NextPageToken"] = reply["NextPageToken"]
