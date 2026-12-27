"""Generate the companion stack while preserving the existing confirmed subscription."""
import json
from pathlib import Path

from stack import attr, ref, resource, sub, parameters as main_parameters

params = {name: {"Type": "String"} for name in ("SnapshotsName", "InventoryName", "CostName")}
params["Recipient"] = {"Type": "String", "NoEcho": True, "AllowedPattern": "[^ @]+@[^ @]+"}
for name in ("Ec2Threshold", "CostThresholdUsd"):
    params[name] = main_parameters[name]

res = {}
res["Topic"] = resource("AWS::SNS::Topic", TopicName=sub("${AWS::StackName}"), DisplayName="AWS Lab")
res["Email"] = resource("AWS::SNS::Subscription", Protocol="email", Endpoint=ref("Recipient"),
                        TopicArn=ref("Topic"))
res["RelayLog"] = resource("AWS::Logs::LogGroup", RetentionInDays=7,
                           LogGroupName=sub("/aws/lambda/${AWS::StackName}-relay"))
env = {"EMAIL_TOPIC": ref("Topic"), "SNAPSHOTS": ref("SnapshotsName"),
       "THRESHOLD": ref("Ec2Threshold"), "COST_THRESHOLD_USD": ref("CostThresholdUsd")}
res["Relay"] = resource("AWS::Lambda::Function", FunctionName=sub("${AWS::StackName}-relay"),
    Role=sub("arn:${AWS::Partition}:iam::${AWS::AccountId}:role/LabRole"), Handler="index.handler",
    Runtime="python3.12", Timeout=30, MemorySize=128, Environment={"Variables": env},
    Code={"ZipFile": Path(__file__).with_name("email_relay.py").read_text(encoding="utf-8")})
res["Relay"]["DependsOn"] = "RelayLog"
res["DeliveryRetry"] = resource("AWS::Lambda::EventInvokeConfig", FunctionName=ref("Relay"),
    Qualifier="$LATEST", MaximumRetryAttempts=2, MaximumEventAgeInSeconds=3600)

for source, prefix, name, pattern in [
    ("Inventory", "", "Ec2", '{ ($.kind = "alert_publish") && ($.pk = "INV#us-east-1#EC2") }'),
    ("Cost", "Cost", "Cost", '{ $.kind = "cost_threshold" }')
]:
    log = "/aws/lambda/${" + source + "Name}"
    env[source.upper() + "_LOG"] = sub(log)
    perm = prefix + "LogsPermission"
    res[perm] = resource("AWS::Lambda::Permission", Action="lambda:InvokeFunction",
        FunctionName=ref("Relay"), Principal="logs.amazonaws.com", SourceAccount=ref("AWS::AccountId"),
        SourceArn=sub("arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:" + log + ":*"))
    res[prefix + "Filter"] = resource("AWS::Logs::SubscriptionFilter",
        FilterName="LearnerLab" + name + "ThresholdEmail", LogGroupName=sub(log),
        DestinationArn=attr("Relay"), FilterPattern=pattern)
    res[prefix + "Filter"]["DependsOn"] = perm

if __name__ == "__main__":
    print(json.dumps({"AWSTemplateFormatVersion": "2010-09-09", "Parameters": params, "Resources": res,
                      "Outputs": {"EmailTopic": {"Value": ref("Topic")}, "RelayName": {"Value": ref("Relay")}}}))
