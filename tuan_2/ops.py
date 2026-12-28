"""Run in AWS CloudShell with boto3. Cleanup defaults to inventory only."""
import argparse
import hashlib
import os
import secrets
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

REGION = "us-east-1"
PROJECT = "learner-lab-ops-dashboard"
MAIN = "learner-lab-ops-week2"
MAIL = "learner-lab-ops-ec2-email"
ROOT = Path(__file__).resolve().parent


def tags(owner):
    if not owner.strip():
        raise ValueError("Owner required")
    return [{"Key":"Project","Value":PROJECT},{"Key":"Owner","Value":owner}]


def create(s3, account, owner):
    labels = tags(owner)
    name = f"{PROJECT}-{account}-{secrets.token_hex(5)}"
    if any(b["Name"] == name for b in s3.list_buckets()["Buckets"]):
        raise ValueError("Bucket exists")
    s3.create_bucket(Bucket=name, ObjectOwnership="BucketOwnerEnforced")
    args = dict(Bucket=name, ExpectedBucketOwner=account)
    blocks = dict(BlockPublicAcls=True, IgnorePublicAcls=True,
                  BlockPublicPolicy=True, RestrictPublicBuckets=True)
    s3.put_public_access_block(**args, PublicAccessBlockConfiguration=blocks)
    s3.put_bucket_tagging(**args, Tagging={"TagSet":labels})
    if s3.get_public_access_block(**args)["PublicAccessBlockConfiguration"] != blocks:
        raise RuntimeError("Private settings mismatch")
    owned(s3.get_bucket_tagging(**args)["TagSet"], owner)
    print("export DASHBOARD_BUCKET=" + name)


def owned(labels, owner):
    if not all(t in labels for t in tags(owner)):
        raise ValueError("Project/Owner mismatch")


def status(api, token):
    today = datetime.now(timezone.utc).date()
    url = f"{api}?region={REGION}&startDate={today}&endDate={today+timedelta(days=1)}"
    try:
        with urlopen(Request(url, headers={"Authorization":"Bearer "+token}),timeout=12) as r:
            return r.status
    except HTTPError as exc:
        return exc.code


def rotate(cf, hours):
    stack = cf.describe_stacks(StackName=MAIN)["Stacks"][0]
    api = next(x["OutputValue"] for x in stack["Outputs"] if x["OutputKey"]=="ApiUrl")
    if not api.startswith("https://") or not api.endswith(".execute-api.us-east-1.amazonaws.com/week2/summary") or "/" in api[8:].split(".")[0]:
        raise ValueError("Unexpected API")
    token = ROOT/".demo-token"
    before = token.read_text().strip()
    new = secrets.token_urlsafe(32)
    deadline = str(int(time.time()) + hours*3600)
    changed = {"TokenHash":hashlib.sha256(new.encode()).hexdigest(),"TokenExpiresAt":deadline}
    keys = {p["ParameterKey"] for p in stack["Parameters"]}
    if not changed.keys() <= keys:
        raise ValueError("Deploy updated stack first")
    pending = ROOT/".demo-token.pending"
    with pending.open("x") as file:
        file.write(new+"\n")
    params = [dict(ParameterKey=k, **({"ParameterValue":changed[k]} if k in changed
               else {"UsePreviousValue":True})) for k in keys]
    cf.update_stack(StackName=stack["StackId"],UsePreviousTemplate=True,Parameters=params)
    cf.get_waiter("stack_update_complete").wait(StackName=stack["StackId"])
    pending.replace(token)
    (ROOT/".demo-expiry").write_text(deadline+"\n")
    for _ in range(12):
        codes = status(api,before),status(api,new)
        if codes == (401,200):
            break
        time.sleep(5)
    print("Old HTTP", codes[0], "New HTTP", codes[1], "Expires UTC", datetime.fromtimestamp(int(deadline), timezone.utc))
    if codes != (401,200):
        raise RuntimeError("Check API after rotation")


def cleanup(client, account, owner, confirmation=None):
    cf, s3 = client("cloudformation"),client("s3")
    stacks = [cf.describe_stacks(StackName=name)["Stacks"][0] for name in (MAIL, MAIN)]
    for stack in stacks:
        owned(stack["Tags"],owner)
    bucket = next(p["ParameterValue"] for p in stacks[1]["Parameters"] if p["ParameterKey"]=="ArtifactBucket")
    args = dict(Bucket=bucket, ExpectedBucketOwner=account)
    owned(s3.get_bucket_tagging(**args)["TagSet"],owner)
    objects = []
    for page in s3.get_paginator("list_object_versions").paginate(**args):
        objects += [(v["Key"],v["VersionId"]) for group in ("Versions","DeleteMarkers") for v in page.get(group,[])]
    print("PREVIEW", MAIL, MAIN, "including DynamoDB, logs, alarms, queues and SNS")
    print("S3", bucket, "object versions and markers", len(objects))
    machines, disks = [], []
    for region in (REGION,"us-west-2"):
        ec = client("ec2",region_name=region)
        filters = [{"Name":"tag:"+t["Key"], "Values":[t["Value"]]} for t in tags(owner)]
        for page in ec.get_paginator("describe_instances").paginate(Filters=filters):
            for group in page["Reservations"]:
                for vm in group["Instances"]:
                    if vm["State"]["Name"] in ("terminated","shutting-down"):
                        continue
                    print(region,vm["InstanceId"],vm["State"]["Name"],"attached",[
                        (m["Ebs"]["VolumeId"],m["Ebs"]["DeleteOnTermination"])
                        for m in vm["BlockDeviceMappings"] if "Ebs" in m])
                    machines.append((ec,vm))
        for page in ec.get_paginator("describe_volumes").paginate(Filters=filters):
            for vol in page["Volumes"]:
                print(region,vol["VolumeId"],vol["State"])
                disks.append((ec,vol))
    if confirmation is None:
        print("Preview only. No changes.")
        return
    if confirmation != f"DELETE-{account}-{bucket}":
        raise ValueError("Wrong confirmation")
    for ec,vm in machines:
        if vm["State"]["Name"] != "stopped":
            raise ValueError("Stop project instances first")
        for mapping in vm["BlockDeviceMappings"]:
            if "Ebs" in mapping:
                ebs = mapping["Ebs"]
                if not any(c is ec and v["VolumeId"] == ebs["VolumeId"] for c,v in disks):
                    raise ValueError("Check ownership tags on attached disk")
    auto = {m["Ebs"]["VolumeId"] for _,vm in machines for m in vm["BlockDeviceMappings"]
            if "Ebs" in m and m["Ebs"]["DeleteOnTermination"]}
    for ec,vm in machines:
        ids = [vm["InstanceId"]]
        ec.terminate_instances(InstanceIds=ids)
        ec.get_waiter("instance_terminated").wait(InstanceIds=ids)
    for ec,vol in disks:
        vid = vol["VolumeId"]
        if vid not in auto:
            ec.get_waiter("volume_available").wait(VolumeIds=[vid])
            ec.delete_volume(VolumeId=vid)
    for stack in stacks:
        cf.delete_stack(StackName=stack["StackId"])
        cf.get_waiter("stack_delete_complete").wait(StackName=stack["StackId"])
    for key,version in objects:
        s3.delete_object(**args,Key=key,VersionId=version)
    s3.delete_bucket(**args)


def main():
    import boto3
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action",required=True)
    commands.add_parser("bucket").add_argument("--owner",required=True)
    commands.add_parser("rotate").add_argument("--hours",type=int,choices=range(1,169),default=24)
    preview = commands.add_parser("cleanup")
    preview.add_argument("--owner",required=True)
    preview.add_argument("--confirm-delete")
    commands.add_parser("alarm-test")
    args = parser.parse_args()
    client = boto3.Session(region_name=REGION).client
    account = client("sts").get_caller_identity()["Account"]
    print(account,REGION,datetime.now(timezone.utc).isoformat(),args.action)
    if args.action=="bucket":
        create(client("s3"),account,args.owner)
    elif args.action=="rotate":
        rotate(client("cloudformation"),args.hours)
    elif args.action=="alarm-test":
        cw = client("cloudwatch")
        name = MAIL+"-Inventory"
        alarm = cw.describe_alarms(AlarmNames=[name])["MetricAlarms"][0]
        if alarm["StateValue"]!="OK" or not alarm["ActionsEnabled"]:
            raise RuntimeError("Wait for enabled alarm in OK state")
        cw.set_alarm_state(AlarmName=name,StateValue="ALARM",StateReason="TEST 655 - simulated state, no Lambda failure")
        print(name, "simulated ALARM requested. Verify history and inbox.")
    else:
        cleanup(client,account,args.owner,args.confirm_delete)


if __name__=="__main__":
    main()

