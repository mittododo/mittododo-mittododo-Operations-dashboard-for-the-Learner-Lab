"""Offline smoke tests for the read handler with an in-memory DynamoDB substitute."""
import hashlib
import importlib
import json
import os
import sys
from datetime import datetime, timezone
from types import SimpleNamespace
from urllib.parse import urlencode
from unittest.mock import patch

origin = "https://example-bucket.s3.us-east-1.amazonaws.com"
token = "offline-test-token"
now = datetime.now(timezone.utc).isoformat()
items = {
    ("INV#us-east-1#EC2", "LATEST"): {
        "observedAt": now, "versionKey": "v1", "payload": {"running": 0}, "outcome": "EMPTY"},
    ("INV#us-east-1#EC2", "LAST_ATTEMPT"): {
        "observedAt": now, "versionKey": "v2", "outcome": "ERROR", "errorCode": "AccessDenied"},
}
calls = []


def get_item(Key, **kwargs):
    calls.append((Key["PK"], Key["SK"]))
    item = items.get(calls[-1])
    return {"Item": item} if item else {}


def resource(name):
    assert name == "dynamodb"
    return SimpleNamespace(Table=lambda _: SimpleNamespace(get_item=get_item))


def client(name):
    raise AssertionError("Unexpected AWS client " + name)


env = {"TABLE_NAME": "offline", "TOKEN_EXPIRES_AT": "4102444800", "TOKEN_HASH": hashlib.sha256(token.encode()).hexdigest(),
       "UI_ORIGIN": origin, "AWS_REGION": "us-east-1"}
with patch.dict(os.environ, env), patch.dict(sys.modules, {"boto3": SimpleNamespace(resource=resource,client=client)}):
    reader = importlib.import_module("reader")
    args = {"region":"us-east-1","startDate":"2026-12-10","endDate":"2026-12-12"}
    def call(n, params, proof=token, request_origin=origin):
        auth = {"origin": request_origin}
        if proof:
            auth["authorization"] = "Bearer "+proof
        reply = reader.handler({"headers":auth,"queryStringParameters":params,
            "requestContext":{"requestId":f"offline-gateway-{n}"}}, SimpleNamespace(aws_request_id=f"offline-{n}"))
        return reply, json.loads(reply["body"])
    assert call("bad-token", args, "wrong")[0]["statusCode"] == 401
    assert call("no-token", args, "")[0]["statusCode"] == 401
    assert call("bad-date", {**args, "startDate":"2026-02-30"})[0]["statusCode"] == 400
    assert call("bad-region", {**args, "region":"us-west-2"})[0]["statusCode"] == 400
    assert not calls
    cases = []
    for i in range(1,11):
        before = len(calls)
        result, data = call(i, args)
        assert result["statusCode"] == 200
        assert result["headers"]["Access-Control-Allow-Origin"] == origin
        assert data["inventory"]["EC2"]["data"]["running"] == 0
        assert data["inventory"]["EC2"]["status"] == "STALE"
        cases.append({"run":i, "status":result["statusCode"], "dynamoReads":len(calls)-before})
    assert "Access-Control-Allow-Origin" not in call("cors", args, request_origin="https://example.invalid")[0]["headers"]
    print(json.dumps({"testMode":"offline / fake DynamoDB", "params":urlencode(args),
                      "checks":["token missing/wrong","malformed date","wrong region","stale cache","CORS origin"],
                      "refreshes":cases, "costExplorerClientCalls":0}, indent=2))
