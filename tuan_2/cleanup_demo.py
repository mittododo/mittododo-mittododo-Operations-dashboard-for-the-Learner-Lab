"""Inspect the two lab regions and optionally stop only the named demo EC2."""
import argparse
import re

import boto3
from check_lab import audit, PROJECT, REGION


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--stop", metavar="INSTANCE_ID", help="Opt in to stopping exactly this demo instance")
    cli.add_argument("--owner", default="24110012")
    args = cli.parse_args()
    client = boto3.client("ec2", region_name=REGION)
    filters = [{"Name": "tag:Name", "Values": ["demo-dashboard-ec2"]},
               {"Name": "instance-state-name", "Values": ["running", "stopped", "stopping", "pending"]}]
    machines = [vm for page in client.get_paginator("describe_instances").paginate(Filters=filters)
                for group in page["Reservations"] for vm in group["Instances"]]
    print("Selected demo machines", [(v["InstanceId"], v["State"]["Name"]) for v in machines])
    if args.stop:
        if not re.fullmatch("i-[a-f0-9]{17}", args.stop) or len(machines) != 1 or machines[0]["InstanceId"] != args.stop:
            cli.error("Expected exactly one demo-dashboard-ec2 matching the supplied ID")
        vm = machines[0]
        tags = {t["Key"]: t["Value"] for t in vm["Tags"]}
        if (vm["RootDeviceType"] != "ebs" or vm["State"]["Name"] != "running"
                or tags.get("Owner", args.owner) != args.owner or tags.get("Project", PROJECT) != PROJECT):
            cli.error("State, storage or owner/project mismatch")
        client.stop_instances(InstanceIds=[args.stop])
        client.get_waiter("instance_stopped").wait(InstanceIds=[args.stop])
        print("Stopped", args.stop)
    else:
        print("Dry run. No resources changed.")
    audit(args.owner)


if __name__ == "__main__":
    main()
