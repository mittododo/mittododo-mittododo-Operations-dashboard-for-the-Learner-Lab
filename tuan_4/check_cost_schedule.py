"""Read-only proof of today's 05:00 UTC Cost run. Never invokes a Lambda."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def matches(start, record, latest, api):
    result = record.get("result", {})
    version = result.get("versionKey", "")
    prefix = start.strftime("%Y-%m-%dT%H:%M:")
    return (record.get("kind") == "cost_complete" and record.get("trigger") == "aws.events"
            and result.get("outcome") == "OK" and version.startswith(prefix)
            and version == latest.get("versionKey") and api.get("status") == "OK"
            and result.get("observedAt") is not None
            and result["observedAt"] == latest.get("observedAt") == api.get("observedAt")
            and api.get("monthUsd") is not None
            and Decimal(str(api["monthUsd"])) == latest["payload"].get("monthUsd"))


def main():
    import boto3
    session = boto3.Session(region_name="us-east-1")
    stack = session.client("cloudformation").describe_stacks(StackName="learner-lab-ops-week2")["Stacks"][0]
    out = {o["OutputKey"]: o["OutputValue"] for o in stack["Outputs"]}
    now = datetime.now(timezone.utc)
    start = now.replace(hour=5, minute=0, second=0, microsecond=0)
    if now < start:
        raise SystemExit("Not yet 12:00 in Vietnam.")
    events = session.client("events")
    rule = events.describe_rule(Name=out["CostRule"])
    targets = events.list_targets_by_rule(Rule=out["CostRule"])["Targets"]
    if (rule["State"] != "ENABLED" or rule["ScheduleExpression"] != "cron(0 5 * * ? *)"
            or not any(t["Arn"].endswith(":function:" + out["Cost"]) for t in targets)):
        raise SystemExit("Check daily schedule and target.")
    print(session.client("sts").get_caller_identity()["Account"], session.region_name, now.isoformat(), rule["Name"])
    month = start.strftime("%Y-%m")
    table = session.resource("dynamodb").Table(out["Snapshots"])
    latest = table.get_item(Key={"PK": "COST#LAB_ACCOUNT#" + month, "SK": "LATEST"},
                            ConsistentRead=True).get("Item", {})
    token = (Path(__file__).resolve().parents[1] / "tuan_2" / ".demo-token").read_text().strip()
    dates = urlencode(dict(region=session.region_name, startDate=start.date(), endDate=start.date()+timedelta(days=1)))
    with urlopen(Request(out["ApiUrl"]+"?"+dates, headers={"Authorization": "Bearer "+token}), timeout=15) as resp:
        api = json.load(resp)["cost"][month]
    pages = session.client("logs").get_paginator("filter_log_events").paginate(
        logGroupName="/aws/lambda/"+out["Cost"], startTime=int(start.timestamp()*1000),
        endTime=int((start+timedelta(minutes=15)).timestamp()*1000), filterPattern='"cost_complete"')
    for page in pages:
        for event in page["events"]:
            try:
                record = json.loads(event["message"])
            except json.JSONDecodeError:
                continue
            if matches(start, record, latest, api):
                print("MATCH aws.events + LATEST + API", latest["versionKey"], api["observedAt"], api["monthUsd"])
                return
    raise SystemExit("UNVERIFIED: no matching scheduled completion. Check logs, delivery delay and newer snapshots.")


if __name__ == "__main__":
    main()
