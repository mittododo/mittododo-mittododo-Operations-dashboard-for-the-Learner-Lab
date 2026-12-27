"""CloudShell acceptance test. Explicit opt-in only, in us-east-1."""
import argparse
import json
import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import boto3

ROOT = Path(__file__).resolve().parent
REGION = "us-east-1"
UTC = timezone.utc


def client(service):
    return boto3.client(service, region_name=REGION)


def outputs(name):
    stack = client("cloudformation").describe_stacks(StackName=name)["Stacks"][0]
    return {v["OutputKey"]: v["OutputValue"] for v in stack["Outputs"]}


def table(name):
    return boto3.resource("dynamodb", region_name=REGION).Table(name)


def schedule(out, prefix):
    events, lam, logs = client("events"), client("lambda"), client("logs")
    store = table(out["Snapshots"])
    now = datetime.now(UTC)
    cost = out["Cost"]
    daily = events.describe_rule(Name=out["CostRule"])
    arn = lam.get_function_configuration(FunctionName=cost)["FunctionArn"]
    targets = events.list_targets_by_rule(Rule=out["CostRule"])["Targets"]
    if (daily["State"] != "ENABLED" or daily["ScheduleExpression"] != "cron(30 1 * * ? *)"
            or not any(t["Arn"] == arn for t in targets)):
        raise RuntimeError("Unexpected Cost rule or target")
    month = now.strftime("%Y-%m")
    pk = "COST#LAB_ACCOUNT#" + month
    history = store.query(KeyConditionExpression="PK = :pk AND begins_with(SK, :p)",
                          ExpressionAttributeValues={":pk": pk, ":p": "SNAP#"},
                          ProjectionExpression="versionKey, observedAt")
    print("HISTORY_0130", [r["versionKey"] for r in history["Items"] if "T01:30:" in r["versionKey"]])
    calls = store.get_item(Key={"PK":"COST#BUDGET","SK":now.date().isoformat()},
                           ConsistentRead=True).get("Item", {}).get("calls", 0)
    due = (now + timedelta(minutes=3)).replace(second=0, microsecond=0)
    if calls >= 3 or due.date() != now.date() or (due.hour == 1 and due.minute == 30):
        raise RuntimeError("No safe slot for the probe")
    cron = due.strftime("cron(%M %H %d %m ? %Y)")
    print("ONCE", prefix, cron, "daily", daily["ScheduleExpression"], "callsBefore", calls)
    with ExitStack() as cleanup:
        rule = events.put_rule(Name=prefix, ScheduleExpression=cron, State="ENABLED")
        cleanup.callback(events.delete_rule, Name=prefix)
        lam.add_permission(FunctionName=cost, StatementId=prefix, Action="lambda:InvokeFunction",
                           Principal="events.amazonaws.com", SourceArn=rule["RuleArn"])
        cleanup.callback(lam.remove_permission, FunctionName=cost, StatementId=prefix)
        result = events.put_targets(Rule=prefix, Targets=[{"Id":"Cost", "Arn":arn,
            "RetryPolicy":{"MaximumRetryAttempts":0, "MaximumEventAgeInSeconds":120}}])
        if result["FailedEntryCount"]:
            raise RuntimeError("Cannot attach Cost")
        cleanup.callback(events.remove_targets, Rule=prefix, Ids=["Cost"])
        time.sleep(max(0, due.timestamp() - time.time()))
        while time.time() < due.timestamp() + 160:
            time.sleep(8)
            entries = logs.filter_log_events(logGroupName="/aws/lambda/" + cost,
                startTime=int(due.timestamp()*1000), filterPattern='{ $.kind = "cost_complete" }')
            hits = [json.loads(e["message"]) for e in entries["events"]]
            matches = [x["result"] for x in hits if x.get("trigger") == "aws.events"
                       and x["result"]["versionKey"].startswith(due.strftime("%Y-%m-%dT%H:%M:"))]
            if matches:
                break
        else:
            raise RuntimeError("No scheduled cost_complete")
        version = matches[0]["versionKey"]
        snap, latest = [store.get_item(Key={"PK":pk,"SK":sk}, ConsistentRead=True)["Item"]
                        for sk in ("SNAP#"+version, "LATEST")]
        query = urlencode({"region":REGION, "startDate":now.date().replace(day=1),
                           "endDate":now.date()+timedelta(days=1)})
        token = (ROOT / ".demo-token").read_text().strip()
        req = Request(out["ApiUrl"]+"?"+query, headers={"Authorization":"Bearer "+token})
        with urlopen(req, timeout=15) as response:
            view = json.load(response)["cost"][month]
            status = response.status
        if not (snap["versionKey"] == latest["versionKey"] == version
                and snap["observedAt"] == latest["observedAt"] == view["observedAt"]
                and snap["payload"]["monthUsd"] == Decimal(view["monthUsd"])
                and view["status"] == "OK" and status == 200):
            raise RuntimeError("Scheduled data mismatch")
        print("COST_MATCH", version, snap["observedAt"], status, view["monthUsd"], view["thresholdUsd"])
    print("RULE_CLEAN", prefix, events.describe_rule(Name=out["CostRule"])["ScheduleExpression"])


# Only the isolated functions use these adapters. No CE calls or production writes.
FIXTURE = """
def probe(event, context):
    amount = Decimal(event["usd"])
    if amount not in {Decimal("9.99"), Decimal("10"), Decimal("11")}:
        raise ValueError()
    day = datetime.now(UTC).date().isoformat()
    return cost_snapshot("COST#LAB_ACCOUNT#" + day[:7], version(event, context),
                         [{"day":day, "unit":"USD", "estimated":True, "amount":amount}])
"""

TEST_SUBJECT = """
class TestDelivery:
    def publish(self, **kwargs):
        kwargs["Subject"] = "[TEST 655] Chi phi 10 USD - " + os.environ["RUN_ID"]
        kwargs["Message"] = "MÔ PHỎNG • Không phát sinh chi phí 10 USD.\\n" + kwargs["Message"]
        return boto3.client("sns").publish(**kwargs)
SNS = TestDelivery()
"""

def integration(out, prefix, address):
    topic = outputs("learner-lab-ops-ec2-email")["EmailTopic"]
    page = client("sns").list_subscriptions_by_topic(TopicArn=topic)
    subs = page["Subscriptions"]
    if (page.get("NextToken") or len(subs) != 1 or subs[0]["Protocol"] != "email"
            or subs[0]["Endpoint"] != address or not subs[0]["SubscriptionArn"].startswith("arn:")):
        raise RuntimeError("Recipient mismatch")
    lam, logs = client("lambda"), client("logs")
    role = lam.get_function_configuration(FunctionName=out["Cost"])["Role"]
    if not role.endswith(":role/LabRole"):
        raise RuntimeError("Expected LabRole")
    db = client("dynamodb")
    group = "/aws/lambda/" + prefix + "-cost"
    tags = {"Project":"learner-lab-ops-dashboard", "Owner":address.split("@")[0]}
    with ExitStack() as cleanup:
        db.create_table(TableName=prefix, BillingMode="PAY_PER_REQUEST",
            KeySchema=[{"AttributeName":"PK","KeyType":"HASH"},{"AttributeName":"SK","KeyType":"RANGE"}],
            AttributeDefinitions=[{"AttributeName":k,"AttributeType":"S"} for k in ("PK","SK")],
            Tags=[{"Key":k,"Value":v} for k,v in tags.items()])
        cleanup.callback(db.delete_table, TableName=prefix)
        db.get_waiter("table_exists").wait(TableName=prefix, WaiterConfig={"Delay":3,"MaxAttempts":30})
        store = table(prefix)
        env = {"COST_THRESHOLD_USD":"10","TABLE_NAME":prefix,"SNAPSHOTS":prefix,"EMAIL_TOPIC":topic,
               "INVENTORY_LOG":"unused","COST_LOG":group,"RUN_ID":prefix}
        import io
        import zipfile
        for name, source, adapter, handler in (("cost","collector.py",FIXTURE,"probe"),
                                                 ("relay","email_relay.py",TEST_SUBJECT,"handler")):
            fn = prefix + "-" + name
            log = "/aws/lambda/" + fn
            logs.create_log_group(logGroupName=log)
            cleanup.callback(logs.delete_log_group, logGroupName=log)
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("index.py", (ROOT / source).read_text(encoding="utf8") + adapter)
            function = lam.create_function(FunctionName=fn, Runtime="python3.12", Role=role,
                Handler="index."+handler, Code={"ZipFile":buf.getvalue()}, Timeout=30,
                Environment={"Variables":env}, Tags=tags)
            cleanup.callback(lam.delete_function, FunctionName=fn)
            lam.get_waiter("function_active_v2").wait(FunctionName=fn)
        relay = function["FunctionArn"]
        lam.add_permission(FunctionName=relay, StatementId="Probe", Action="lambda:InvokeFunction",
            Principal="logs.amazonaws.com", SourceAccount=relay.split(":")[4],
            SourceArn="arn:aws:logs:us-east-1:"+relay.split(":")[4]+":log-group:"+group+":*")
        logs.put_subscription_filter(logGroupName=group, filterName="Probe",
            filterPattern='{ $.kind = "cost_threshold" }', destinationArn=relay)
        cleanup.callback(logs.delete_subscription_filter, logGroupName=group, filterName="Probe")
        versions = []
        for usd in ("9.99","10","11"):
            res = lam.invoke(FunctionName=prefix+"-cost", Payload=json.dumps({"usd":usd}).encode())
            if "FunctionError" in res:
                raise RuntimeError(json.load(res["Payload"]).get("errorType"))
            item = json.load(res["Payload"])
            version = item["versionKey"]
            versions.append(version)
            row = store.get_item(Key={"PK":item["PK"],"SK":"SNAP#"+version}, ConsistentRead=True)["Item"]
            if row["payload"]["monthUsd"] != Decimal(usd):
                raise RuntimeError("Wrong test amount")
            print("FIXTURE", usd, version)
            if usd == "9.99":
                time.sleep(5)
                continue
            expected = "cost_email_published" if usd == "10" else "cost_email_duplicate"
            for _ in range(32):
                time.sleep(5)
                entries = logs.filter_log_events(logGroupName=log, filterPattern='{ $.kind = "'+expected+'" }')
                matches = [json.loads(e["message"]) for e in entries["events"] if version in e["message"]]
                if matches:
                    print("RELAY", expected, matches[0]["messageId"])
                    break
            else:
                raise RuntimeError("Missing relay log: "+expected)
        triggers = logs.filter_log_events(logGroupName=group, filterPattern='{ $.kind = "cost_threshold" }')
        actual = [json.loads(e["message"])["version"] for e in triggers["events"]]
        lock = store.get_item(Key={"PK":item["PK"],"SK":"EMAIL#MONTH"}, ConsistentRead=True)["Item"]
        if sorted(actual) != sorted(versions[1:]) or lock["versionKey"] != versions[1]:
            raise RuntimeError("Unexpected trigger or monthly lock")
        print("ALERT_MATCH", len(actual), "events, lock", lock["messageId"])
    db.get_waiter("table_not_exists").wait(TableName=prefix, WaiterConfig={"Delay":3,"MaxAttempts":30})
    print("TEST_CLEAN", prefix)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--schedule", action="store_true", help="One additional real Cost collection")
    parser.add_argument("--integration", action="store_true", help="One TEST email to ALERT_EMAIL")
    args = parser.parse_args()
    if not (args.schedule or args.integration):
        parser.print_help()
        raise SystemExit()
    boto3.setup_default_session(region_name=REGION)
    out = outputs("learner-lab-ops-week2")
    prefix = "lab655-proof-" + uuid.uuid4().hex[:8]
    print("PROBE", prefix)
    with ThreadPoolExecutor(2) as pool:
        tasks = []
        if args.schedule:
            tasks.append(pool.submit(schedule, out, prefix))
        if args.integration:
            tasks.append(pool.submit(integration, out, prefix, os.environ["ALERT_EMAIL"]))
        for task in tasks:
            task.result()
