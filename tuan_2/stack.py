"""Render the CloudFormation template using the packaged code version."""
import json
import sys


def ref(name):
    return {"Ref": name}


def sub(value):
    return {"Fn::Sub": value}


def attr(name, key="Arn"):
    return {"Fn::GetAtt": [name, key]}


def resource(kind, **properties):
    return {"Type": kind, "Properties": properties}


tags = [{"Key": "Project", "Value": "learner-lab-ops-dashboard"}, {"Key": "Owner", "Value": ref("Owner")}]
res = {}
res["Snapshots"] = resource("AWS::DynamoDB::Table", BillingMode="PAY_PER_REQUEST",
    AttributeDefinitions=[{"AttributeName": k, "AttributeType": "S"} for k in ("PK", "SK")],
    KeySchema=[{"AttributeName": "PK", "KeyType": "HASH"}, {"AttributeName": "SK", "KeyType": "RANGE"}],
    TimeToLiveSpecification={"Enabled": True, "AttributeName": "expiresAt"}, Tags=tags)
res["Alerts"] = resource("AWS::SNS::Topic", TopicName=sub("${AWS::StackName}-alerts.fifo"), FifoTopic=True, Tags=tags)
res["VerificationQueue"] = resource("AWS::SQS::Queue", QueueName=sub("${AWS::StackName}-verify.fifo"), FifoQueue=True, SqsManagedSseEnabled=True,
                                    MessageRetentionPeriod=3600, Tags=tags)
res["QueuePolicy"] = resource("AWS::SQS::QueuePolicy", Queues=[ref("VerificationQueue")],
    PolicyDocument={"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "sns.amazonaws.com"},
    "Action": "sqs:SendMessage", "Resource": attr("VerificationQueue"),
    "Condition": {"ArnEquals": {"aws:SourceArn": ref("Alerts")}}}]})
res["VerificationSubscription"] = resource("AWS::SNS::Subscription", Protocol="sqs",
    Endpoint=attr("VerificationQueue"), TopicArn=ref("Alerts"), RawMessageDelivery=True)
res["VerificationSubscription"]["DependsOn"] = "QueuePolicy"

limits = {s.upper()+"_THRESHOLD": ref(s+"Threshold") for s in ("Rds", "SageMaker", "Eks")}
for name, handler, env in (
    ("Inventory", "collector.inventory", {"TOPIC_ARN": ref("Alerts"), **limits, "RESOURCE_THRESHOLD": ref("Ec2Threshold")}),
    ("Cost", "collector.cost", {"COST_THRESHOLD_USD": ref("CostThresholdUsd")}),
    ("Reader", "reader.handler", {"TOKEN_EXPIRES_AT": ref("TokenExpiresAt"), "TOKEN_HASH": ref("TokenHash"), "UI_ORIGIN": ref("UiOrigin")}),
):
    res[name] = resource("AWS::Lambda::Function", Runtime="python3.12", Handler=handler,
        Role=sub("arn:${AWS::Partition}:iam::${AWS::AccountId}:role/LabRole"),
        Code={"S3Bucket": ref("ArtifactBucket"), "S3Key": ref("CodeKey")}, Timeout=30, MemorySize=128,
        Environment={"Variables": {"TABLE_NAME": ref("Snapshots"), **env}}, Tags=tags)
    res[name+"Log"] = resource("AWS::Logs::LogGroup", LogGroupName=sub("/aws/lambda/${"+name+"}"), RetentionInDays=7)
for name, rate in (("Inventory", ref("InventoryRate")), ("Cost", "cron(0 5 * * ? *)")):
    res[name+"Rule"] = resource("AWS::Events::Rule", ScheduleExpression=rate,
        State=ref("ScheduleState" if name=="Inventory" else "CostScheduleState"), Targets=[{"Arn": attr(name), "Id": name}])
    res[name+"Rule"]["DependsOn"] = name + "Log"
    res[name+"AllowEvent"] = resource("AWS::Lambda::Permission", Action="lambda:InvokeFunction",
        FunctionName=ref(name), Principal="events.amazonaws.com", SourceArn=attr(name+"Rule"))

cors_method = "'GET,OPTIONS'"
allow_headers = "'Authorization'"
quoted_origin = sub("'${UiOrigin}'")
cors_gateway = {"gatewayresponse.header.Access-Control-Allow-Origin": quoted_origin}
cors_method_map = {
    "method.response.header.Access-Control-Allow-Origin": quoted_origin,
    "method.response.header.Access-Control-Allow-Methods": cors_method,
    "method.response.header.Access-Control-Allow-Headers": allow_headers,
}
body = {"swagger": "2.0", "info": {"title": "Learner Lab Week 2"},
        "x-amazon-apigateway-request-validators": {"params": {"validateRequestBody": False, "validateRequestParameters": True}},
        "x-amazon-apigateway-gateway-responses": {kind: {"responseParameters": cors_gateway}
                                                for kind in ("DEFAULT_4XX", "DEFAULT_5XX")},
        "paths": {"/summary": {
            "get": {"parameters": [{"name": k, "in": "query", "required": True, "type": "string"}
                                   for k in ("region", "startDate", "endDate")],
                    "x-amazon-apigateway-request-validator": "params",
                    "responses": {"200": {"description": "Snapshot"}},
                    "x-amazon-apigateway-integration": {"type": "aws_proxy", "httpMethod": "POST",
                        "uri": sub("arn:${AWS::Partition}:apigateway:${AWS::Region}:lambda:path/2015-03-31/functions/${Reader.Arn}/invocations")}},
            "options": {"responses": {"204": {"description": "Preflight", "headers": {
                        h: {"type": "string"} for h in ("Access-Control-Allow-Origin", "Access-Control-Allow-Methods", "Access-Control-Allow-Headers")}}},
                        "x-amazon-apigateway-integration": {"type": "mock", "requestTemplates": {"application/json": '{"statusCode":204}'},
                        "responses": {"default": {"statusCode": "204", "responseParameters": cors_method_map}}}}
        }}}
res["Gateway"] = resource("AWS::ApiGateway::RestApi", Body=body, EndpointConfiguration={"Types": ["REGIONAL"]}, Tags=tags)
deployment = "ApiDeployment" + (sys.argv[1][:12] if __name__ == "__main__" else "Preview")
res[deployment] = resource("AWS::ApiGateway::Deployment", RestApiId=ref("Gateway"))
res["Stage"] = resource("AWS::ApiGateway::Stage", RestApiId=ref("Gateway"), DeploymentId=ref(deployment),
                        StageName="week2", Tags=tags, MethodSettings=[{"ResourcePath": "/*", "HttpMethod": "*",
                        "ThrottlingBurstLimit": 20, "ThrottlingRateLimit": 10}])
res["Stage"]["DependsOn"] = "ReaderLog"
res["AllowGateway"] = resource("AWS::Lambda::Permission", Action="lambda:InvokeFunction",
    FunctionName=ref("Reader"), Principal="apigateway.amazonaws.com",
    SourceArn=sub("arn:${AWS::Partition}:execute-api:${AWS::Region}:${AWS::AccountId}:${Gateway}/week2/GET/summary"))

parameters = {k: {"Type": "String"} for k in ("ArtifactBucket", "CodeKey", "Owner", "UiOrigin")}
parameters["Ec2Threshold"] = {"Type": "String", "Default": "1", "AllowedPattern": "[1-9][0-9]*"}
parameters["CostThresholdUsd"] = {"Type": "String", "Default": "10",
    "AllowedPattern": r"(?:[1-9][0-9]*(?:\.[0-9]{1,2})?|0\.(?:[1-9][0-9]?|0[1-9]))"}
for s in ("Rds", "SageMaker", "Eks"):
    parameters[s+"Threshold"] = dict(parameters["Ec2Threshold"])
parameters["TokenExpiresAt"] = {"Type":"String", "AllowedPattern":"[0-9]{10}"}
parameters["TokenHash"] = {"Type": "String", "NoEcho": True, "AllowedPattern": "[a-f0-9]{64}"}
parameters["InventoryRate"] = {"Type": "String", "Default": "rate(15 minutes)",
                               "AllowedValues": ["rate(1 minute)", "rate(15 minutes)"]}
for k in ("ScheduleState", "CostScheduleState"):
    parameters[k] = {"Type": "String", "Default": "DISABLED", "AllowedValues": ["ENABLED", "DISABLED"]}

outputs = {k: {"Value": ref(k)} for k in ("Snapshots", "Alerts", "VerificationQueue", "Inventory", "Cost", "Reader", "InventoryRule", "CostRule")}
outputs["ApiUrl"] = {"Value": sub("https://${Gateway}.execute-api.${AWS::Region}.${AWS::URLSuffix}/week2/summary")}
if __name__ == "__main__":
    json.dump({"AWSTemplateFormatVersion": "2010-09-09", "Parameters": parameters, "Resources": res, "Outputs": outputs}, sys.stdout)
