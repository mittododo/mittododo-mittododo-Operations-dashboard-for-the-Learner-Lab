"""Generate the companion stack while preserving the existing confirmed subscription."""
import json
from pathlib import Path

from stack import attr, ref, resource, sub, parameters as main_parameters

params = {name: {"Type": "String"} for name in ("SnapshotsName", "InventoryName", "CostName")}
params["Recipient"] = {"Type": "String", "NoEcho": True, "AllowedPattern": "[^ @]+@[^ @]+"}
for name in ("Ec2Threshold", "RdsThreshold", "SageMakerThreshold", "EksThreshold", "CostThresholdUsd"):
    params[name] = main_parameters[name]

res = {}
res["Topic"] = resource("AWS::SNS::Topic", TopicName=sub("${AWS::StackName}"), DisplayName="AWS Lab")
res["Email"] = resource("AWS::SNS::Subscription", Protocol="email", Endpoint=ref("Recipient"),
                        TopicArn=ref("Topic"))
res["RelayLog"] = resource("AWS::Logs::LogGroup", RetentionInDays=7,
                           LogGroupName=sub("/aws/lambda/${AWS::StackName}-relay"))
from stack import limits
env = {**limits, "EMAIL_TOPIC": ref("Topic"), "SNAPSHOTS": ref("SnapshotsName"),
       "THRESHOLD": ref("Ec2Threshold"), "COST_THRESHOLD_USD": ref("CostThresholdUsd")}
res["Relay"] = resource("AWS::Lambda::Function", FunctionName=sub("${AWS::StackName}-relay"),
    Role=sub("arn:${AWS::Partition}:iam::${AWS::AccountId}:role/LabRole"), Handler="index.handler",
    Runtime="python3.12", Timeout=30, MemorySize=128, Environment={"Variables": env},
    Code={"ZipFile": Path(__file__).with_name("email_relay.py").read_text(encoding="utf-8")})
res["Relay"]["DependsOn"] = "RelayLog"
res["DeliveryRetry"] = resource("AWS::Lambda::EventInvokeConfig", FunctionName=ref("Relay"),
    Qualifier="$LATEST", MaximumRetryAttempts=2, MaximumEventAgeInSeconds=3600)

for source, prefix, name, pattern in [
    ("Inventory", "", "Ec2", '{ ($.kind = "alert_publish") && (($.pk = "INV#us-east-1#EC2") || ($.pk = "INV#us-east-1#RDS") || ($.pk = "INV#us-east-1#SAGEMAKER") || ($.pk = "INV#us-east-1#EKS")) }'),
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

res["AlarmPolicy"] = resource("AWS::SNS::TopicPolicy", Topics=[ref("Topic")],
    PolicyDocument={"Version":"2012-10-17","Statement":[{
        "Effect":"Allow","Principal":{"Service":"cloudwatch.amazonaws.com"},
        "Action":"sns:Publish","Resource":ref("Topic"),
        "Condition":{"StringEquals":{"aws:SourceAccount":ref("AWS::AccountId")},
        "ArnLike":{"aws:SourceArn":sub("arn:${AWS::Partition}:cloudwatch:${AWS::Region}:${AWS::AccountId}:alarm:${AWS::StackName}-*")}}}]})
for name in ("Inventory", "Cost", "Relay", "Api"):
    api = name == "Api"
    dimensions = ([{"Name":"ApiName","Value":"Learner Lab Week 2"},{"Name":"Stage","Value":"week2"}]
                  if api else [{"Name":"FunctionName","Value":ref("Relay" if name=="Relay" else name+"Name")}])
    res[name+"Alarm"] = resource("AWS::CloudWatch::Alarm",
        AlarmName=sub("${AWS::StackName}-"+name), Namespace="AWS/ApiGateway" if api else "AWS/Lambda",
        MetricName="5XXError" if api else "Errors", Dimensions=dimensions,
        Statistic="Sum", Period=60, EvaluationPeriods=1, Threshold=1,
        ComparisonOperator="GreaterThanOrEqualToThreshold", TreatMissingData="notBreaching",
        AlarmActions=[ref("Topic")])
    res[name+"Alarm"]["DependsOn"] = "AlarmPolicy"

if __name__ == "__main__":
    print(json.dumps({"AWSTemplateFormatVersion": "2010-09-09", "Parameters": params, "Resources": res,
                      "Outputs": {"EmailTopic": {"Value": ref("Topic")}, "RelayName": {"Value": ref("Relay")}}}))
