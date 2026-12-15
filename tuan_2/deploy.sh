#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=''
bucket=learner-lab-ops-dashboard-w1-2b7e1a
stack=learner-lab-ops-week2
rate=rate\(15\ minutes\)
if [[ ${1:-} == --quick ]]; then rate=rate\(1\ minute\); fi
cd "$(dirname "$0")"
umask 077
owner=$(aws s3api get-bucket-tagging --bucket "$bucket" --query "TagSet[?Key=='Owner'].Value | [0]" --output text)
if [[ -z "$owner" || "$owner" == None ]]; then printf 'Missing Owner on the existing project bucket\n'; exit 1; fi
blocks=$(aws s3api get-public-access-block --bucket "$bucket" --query 'PublicAccessBlockConfiguration.[BlockPublicAcls,IgnorePublicAcls,BlockPublicPolicy,RestrictPublicBuckets]' --output text)
if [[ "$blocks" != $'True\tTrue\tTrue\tTrue' ]]; then printf 'Expected four S3 Block Public Access settings\n'; exit 1; fi
if [[ ! -s .demo-token ]]; then python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > .demo-token; fi
hash=$(python3 -c 'import hashlib,pathlib; print(hashlib.sha256(pathlib.Path(".demo-token").read_bytes().strip()).hexdigest())')
python3 -m zipfile -c lambda.zip collector.py reader.py
code_id=$(sha256sum lambda.zip | cut -d' ' -f1)
code_key="week2/artifacts/$code_id.zip"
aws s3 cp lambda.zip "s3://$bucket/$code_key" --only-show-errors
template_id=$(sha256sum stack.py | cut -d' ' -f1)
python3 stack.py "$template_id" > stack.json
aws cloudformation deploy --stack-name "$stack" --template-file stack.json --no-fail-on-empty-changeset \
  --parameter-overrides "ArtifactBucket=$bucket" "CodeKey=$code_key" "Owner=$owner" \
  "UiOrigin=https://$bucket.s3.us-east-1.amazonaws.com" "TokenHash=$hash" \
  "InventoryRate=$rate" "ScheduleState=ENABLED" "CostScheduleState=ENABLED" \
  --tags Project=learner-lab-ops-dashboard "Owner=$owner"
aws cloudformation describe-stacks --stack-name "$stack" --query 'Stacks[0].Outputs' --output json > stack-outputs.json
api=$(python3 -c 'import json; print(next(o["OutputValue"] for o in json.load(open("stack-outputs.json")) if o["OutputKey"]=="ApiUrl"))')
sed "s|__API_URL__|$api|" index.html > dashboard.html
aws s3 cp dashboard.html "s3://$bucket/dashboard/index.html" --only-show-errors \
  --content-type 'text/html; charset=utf-8' --content-disposition inline --cache-control no-store
printf 'Deployment and private S3 upload complete.\n'
