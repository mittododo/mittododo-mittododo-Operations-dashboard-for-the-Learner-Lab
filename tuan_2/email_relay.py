"""CloudWatch Logs -> immutable snapshot -> SNS Standard email."""
import base64
import gzip
import json
import os
import re
import time
import uuid
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError

TABLE = boto3.resource("dynamodb").Table(os.environ["SNAPSHOTS"])
SNS = boto3.client("sns")


def publish_once(key, subject, message, version):
    now = int(time.time())
    lease = str(uuid.uuid4())
    try:
        TABLE.put_item(Item={**key, "leaseId": lease, "leaseUntil": now + 45,
                             "expiresAt": now + 60 * 86400, "versionKey": version},
                       ConditionExpression="attribute_not_exists(PK) OR leaseUntil < :now",
                       ExpressionAttributeValues={":now": now})
    except ClientError as error:
        if error.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
        if TABLE.get_item(Key=key, ConsistentRead=True).get("Item", {}).get("messageId"):
            return None
        raise RuntimeError("Pending notification. Retry after the lease expires.") from error

    # If SNS times out, let the lease expire before Lambda retries.
    mid = SNS.publish(TopicArn=os.environ["EMAIL_TOPIC"], Subject=subject, Message=message)["MessageId"]
    TABLE.update_item(Key=key, ConditionExpression="leaseId = :id",
                      UpdateExpression="SET messageId = :mid REMOVE leaseUntil, leaseId",
                      ExpressionAttributeValues={":id": lease, ":mid": mid})
    return mid


def notify(event, group):
    pk = event.get("pk", "")
    version = event.get("version")
    region = os.environ["AWS_REGION"]
    service = pk.split("#")[-1] if isinstance(pk, str) else ""
    inventory = (group == os.environ["INVENTORY_LOG"] and event.get("kind") == "alert_publish"
           and service in ("EC2", "RDS", "SAGEMAKER", "EKS") and pk == f"INV#{region}#{service}")
    cost = (group == os.environ["COST_LOG"] and event.get("kind") == "cost_threshold"
            and re.fullmatch(r"COST#LAB_ACCOUNT#\d{4}-(0[1-9]|1[0-2])", pk))
    if not (inventory or cost) or not version:
        return
    snap = TABLE.get_item(Key={"PK": pk, "SK": "SNAP#" + version}, ConsistentRead=True)["Item"]
    if snap["outcome"] != "OK" or snap["versionKey"] != version:
        return
    payload = snap["payload"]
    if inventory:
        fields = {"EC2": ("running",), "RDS": ("available",), "EKS": ("active",),
                  "SAGEMAKER": ("endpoints", "notebooks")}
        count = sum(int(payload[field]) for field in fields[service])
        threshold = int(os.environ["THRESHOLD" if service == "EC2" else service + "_THRESHOLD"])
        if count < threshold or int(event.get("threshold", threshold)) != threshold:
            return
        kind, sk = service.lower(), f"EMAIL#{service}#" + version
        title = f"{service} cham nguong"
        body = f"Vùng {region}\nSố {service} hoạt động {count}\nNgưỡng {threshold}"
    else:
        threshold = Decimal(os.environ["COST_THRESHOLD_USD"])
        if payload.get("thresholdUsd") != threshold or payload["monthUsd"] < threshold:
            return
        kind, sk = "cost", "EMAIL#MONTH"
        title = "Chi phi cham nguong"
        body = (f"Tháng UTC {pk[-7:]}\nChi phí ước tính toàn tài khoản từ đầu tháng "
                f"{payload['monthUsd']:f} USD\nNgưỡng {threshold:f} USD\n"
                "Vui lòng kiểm tra Cost Explorer và các tài nguyên còn chạy.")
    message = f"Đề tài 655 · AWS Learner Lab\n{body}\nCập nhật UTC {snap['observedAt']}\nSnapshot {version}"
    mid = publish_once({"PK": pk, "SK": sk}, "AWS Learner Lab - " + title, message, version)
    print(json.dumps({"kind": kind + ("_email_published" if mid else "_email_duplicate"),
                      "version": version, "messageId": mid}))


def handler(event, context):
    batch = json.loads(gzip.decompress(base64.b64decode(event["awslogs"]["data"])))
    if batch.get("messageType") != "DATA_MESSAGE":
        return
    failed = 0
    for record in batch["logEvents"]:
        try:
            notify(json.loads(record["message"]), batch["logGroup"])
        except Exception as exc:
            print(json.dumps({"kind": "email_error", "type": type(exc).__name__}))
            failed += 1
    if failed:
        raise RuntimeError(f"Retry {failed} failed notification(s)")
