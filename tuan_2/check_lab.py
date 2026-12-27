"""Run in CloudShell. No secrets or instance names are printed."""
import argparse
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

import boto3

REGION = "us-east-1"
MAIN = "learner-lab-ops-week2"
MAIL = "learner-lab-ops-ec2-email"
PROJECT = "learner-lab-ops-dashboard"


def outputs(name):
    stack = boto3.client("cloudformation", region_name=REGION).describe_stacks(StackName=name)["Stacks"][0]
    print(name, stack["StackStatus"])
    return {o["OutputKey"]: o["OutputValue"] for o in stack["Outputs"]}


def audit(owner):
    for region in (REGION, "us-west-2"):
        client = boto3.client("resourcegroupstaggingapi", region_name=region)
        tags = [{"Key": "Project", "Values": [PROJECT]}, {"Key": "Owner", "Values": [owner]}]
        services = {}
        for page in client.get_paginator("get_resources").paginate(TagFilters=tags):
            for item in page["ResourceTagMappingList"]:
                service = item["ResourceARN"].split(":")[2]
                services[service] = services.get(service, 0) + 1
        ec2 = boto3.client("ec2", region_name=region)
        def count(op, key, field, value):
            return sum(len(p[key]) for p in ec2.get_paginator(op).paginate(
                Filters=[{"Name": field, "Values": [value]}]))
        print(region, services, "account running", sum(len(r["Instances"]) for p in ec2.get_paginator("describe_instances").paginate(
                  Filters=[{"Name": "instance-state-name", "Values": ["running"]}]) for r in p["Reservations"]),
              "EBS available", count("describe_volumes","Volumes","status","available"),
              "unassociated EIP", sum("AssociationId" not in x for x in ec2.describe_addresses()["Addresses"]))


def check(run=False, cost=False):
    now = datetime.now(timezone.utc)
    print("UTC", now.isoformat())
    out, mail = outputs(MAIN), outputs(MAIL)
    bucket = os.getenv("DASHBOARD_BUCKET", "learner-lab-ops-dashboard-w1-2b7e1a")
    s3 = boto3.client("s3", region_name=REGION)
    tags = {t["Key"]: t["Value"] for t in s3.get_bucket_tagging(Bucket=bucket)["TagSet"]}
    assert tags["Project"] == PROJECT
    assert sum(s3.get_public_access_block(Bucket=bucket)["PublicAccessBlockConfiguration"].values()) == 4
    print("S3 block 4/4", "dashboard bytes", s3.head_object(Bucket=bucket, Key="dashboard/index.html")["ContentLength"])
    sns = boto3.client("sns", region_name=REGION)
    subs = sns.list_subscriptions_by_topic(TopicArn=mail["EmailTopic"])["Subscriptions"]
    confirmed = sum(s["Protocol"] == "email" and s["SubscriptionArn"].startswith("arn:") for s in subs)
    print("Confirmed email", confirmed)
    assert confirmed == 1 and len(subs) == 1
    table = boto3.resource("dynamodb", region_name=REGION).Table(out["Snapshots"])
    logs = boto3.client("logs", region_name=REGION)
    lam = boto3.client("lambda", region_name=REGION)
    events = boto3.client("events", region_name=REGION)
    results = {}
    for name in ("Inventory", "Cost"):
        rule = events.describe_rule(Name=out[name+"Rule"])
        filters = logs.describe_subscription_filters(logGroupName="/aws/lambda/"+out[name])["subscriptionFilters"]
        linked = any(f["destinationArn"].endswith(":"+mail["RelayName"]) for f in filters)
        print(name, rule["State"], rule["ScheduleExpression"], "relay", linked)
        assert linked and rule["State"] == "ENABLED"
        if (name == "Inventory" and run) or (name == "Cost" and cost):
            reply = lam.invoke(FunctionName=out[name], Payload=b"{}")
            assert "FunctionError" not in reply
            result = json.load(reply["Payload"])
            results[name] = result["ec2"] if name == "Inventory" else result
            print(name, results[name]["outcome"], results[name]["versionKey"])
    day = now.date()
    args = {"startDate": day.replace(day=1), "endDate": day+timedelta(days=1), "region": REGION}
    token = Path(__file__).with_name(".demo-token").read_text().strip()
    req = Request(out["ApiUrl"]+"?"+urlencode(args), headers={"Authorization":"Bearer "+token})
    with urlopen(req, timeout=15) as response:
        data = json.load(response)
        print("API", response.status, {k:v["status"] for k,v in data["inventory"].items()})
    month = day.strftime("%Y-%m")
    for name, pk, view in [("Inventory", "INV#us-east-1#EC2", data["inventory"]["EC2"]),
                           ("Cost", "COST#LAB_ACCOUNT#"+month, data["cost"][month])]:
        snap = table.get_item(Key={"PK":pk,"SK":"LATEST"}, ConsistentRead=True)["Item"]
        print(name, "LATEST", snap["observedAt"], "API time match", snap["observedAt"] == view["observedAt"])
        assert snap["observedAt"] == view["observedAt"]
        if name in results:
            assert snap["versionKey"] == results[name]["versionKey"]
        if name == "Inventory":
            assert snap["details"] == view["instances"]
            assert int(view["data"]["running"]) == snap["payload"]["running"]
            print("running", view["data"]["running"], "details", len(view["instances"]))
        else:
            from decimal import Decimal
            print("USD", view.get("monthUsd"), "threshold", view.get("thresholdUsd"), "reached", view.get("reached"))
            assert Decimal(view["monthUsd"]) == snap["payload"]["monthUsd"]
            assert Decimal(view["thresholdUsd"]) == Decimal(os.getenv("COST_THRESHOLD_USD", "10"))
    audit(tags["Owner"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory", action="store_true", help="Invoke Inventory once")
    parser.add_argument("--cost", action="store_true", help="Invoke Cost, consumes CE page allowance")
    flags = parser.parse_args()
    check(flags.inventory, flags.cost)
