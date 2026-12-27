"""Control the two project schedules via CloudFormation in AWS CloudShell."""
import argparse

STACK = "learner-lab-ops-week2"
REGION = "us-east-1"
RULES = {"Inventory": "ScheduleState", "Cost": "CostScheduleState"}


def inspect(cf, events, stack_id=STACK):
    stack = cf.describe_stacks(StackName=stack_id)["Stacks"][0]
    if stack["StackStatus"] not in {"CREATE_COMPLETE", "UPDATE_COMPLETE", "UPDATE_ROLLBACK_COMPLETE"}:
        raise RuntimeError("Check CloudFormation first: " + stack["StackStatus"])
    params = {p["ParameterKey"]: p.get("ParameterValue") for p in stack["Parameters"]}
    outputs = {p["OutputKey"]: p["OutputValue"] for p in stack["Outputs"]}
    states = set()
    for name, key in RULES.items():
        rule_name = outputs[name + "Rule"]
        rule = events.describe_rule(Name=rule_name)
        targets = events.list_targets_by_rule(Rule=rule_name)
        expected = params["InventoryRate"] if name == "Inventory" else "cron(30 1 * * ? *)"
        print(name, rule["State"], rule["ScheduleExpression"])
        if (rule["State"] != params[key] or rule["ScheduleExpression"] != expected
                or targets.get("NextToken") or len(targets["Targets"]) != 1
                or not targets["Targets"][0]["Arn"].endswith(":function:" + outputs[name])):
            raise RuntimeError("Unexpected state, schedule or target: " + name)
        states.add(rule["State"])
    if len(states) != 1:
        raise RuntimeError("Mixed states: review both rules in CloudFormation before changing them")
    return stack["StackId"], params, states.pop()


def manage(cf, events, action="status", apply=False):
    stack_id, params, state = inspect(cf, events)
    if action == "status":
        return
    desired = {"pause": "DISABLED", "resume": "ENABLED"}[action]
    if state == desired:
        print("Already", desired)
        return
    print("Both rules:", state, "->", desired)
    if not apply:
        print("Preview only. Use --apply to update.")
        return
    changes = [{"ParameterKey": key, **({"ParameterValue": desired} if key in RULES.values()
                else {"UsePreviousValue": True})} for key in params]
    cf.update_stack(StackName=stack_id, UsePreviousTemplate=True, Parameters=changes)
    cf.get_waiter("stack_update_complete").wait(StackName=stack_id)
    if inspect(cf, events, stack_id)[2] != desired:
        raise RuntimeError("State not confirmed. Check CloudFormation and EventBridge.")
    print("Verified", desired)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["status", "pause", "resume"], nargs="?", default="status")
    parser.add_argument("--apply", action="store_true", help="Apply the previewed change to both rules")
    args = parser.parse_args()
    import boto3
    manage(boto3.client("cloudformation", region_name=REGION),
           boto3.client("events", region_name=REGION), args.action, args.apply)
