#!/usr/bin/env bash
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1 AWS_PAGER=''
bucket=${DASHBOARD_BUCKET:-learner-lab-ops-dashboard-w1-2b7e1a}
ec2_limit=${EC2_THRESHOLD:-1}
cost_limit=${COST_THRESHOLD_USD:-10}
email_stack=learner-lab-ops-ec2-email
stack=learner-lab-ops-week2
rate=rate\(15\ minutes\)
if [[ ${1:-} == --quick ]]; then rate=rate\(1\ minute\); fi
cd "$(dirname "$0")"
umask 077
project=$(aws s3api get-bucket-tagging --bucket "$bucket" --query "TagSet[?Key=='Project'].Value | [0]" --output text)
[[ "$project" == learner-lab-ops-dashboard ]] || { echo 'Wrong project bucket'; exit 1; }
owner=$(aws s3api get-bucket-tagging --bucket "$bucket" --query "TagSet[?Key=='Owner'].Value | [0]" --output text)
if [[ -z "$owner" || "$owner" == None ]]; then printf 'Missing Owner on the existing project bucket\n'; exit 1; fi
blocks=$(aws s3api get-public-access-block --bucket "$bucket" --query 'PublicAccessBlockConfiguration.[BlockPublicAcls,IgnorePublicAcls,BlockPublicPolicy,RestrictPublicBuckets]' --output text)
if [[ "$blocks" != $'True\tTrue\tTrue\tTrue' ]]; then printf 'Expected four S3 Block Public Access settings\n'; exit 1; fi
if [[ ! -s .demo-token ]]; then
  if aws cloudformation describe-stacks --stack-name "$stack" >/dev/null 2>&1; then
    echo 'Existing stack. Restore the original .demo-token before deploying.'; exit 1
  fi
  python3 -c 'import secrets; print(secrets.token_urlsafe(32))' > .demo-token
fi
if [[ ! -s .demo-expiry ]]; then
  echo "$(( $(date +%s) + 86400 ))" > .demo-expiry
fi
expiry=$(cat .demo-expiry)
[[ "$expiry" =~ ^[0-9]{10}$ ]] && (( expiry > $(date +%s) )) || { echo 'Rotate expired token first'; exit 1; }
hash=$(python3 -c 'import hashlib,pathlib; print(hashlib.sha256(pathlib.Path(".demo-token").read_bytes().strip()).hexdigest())')
python3 - <<'PY'
import pathlib, zipfile
with zipfile.ZipFile("lambda.zip", "w") as archive:
    for name in ("collector.py", "reader.py"):
        archive.writestr(zipfile.ZipInfo(name), pathlib.Path(name).read_bytes(), zipfile.ZIP_DEFLATED)
PY
code_id=$(sha256sum lambda.zip | cut -d' ' -f1)
code_key="week2/artifacts/$code_id.zip"
aws s3 cp lambda.zip "s3://$bucket/$code_key" --only-show-errors
template_id=$(sha256sum stack.py | cut -d' ' -f1)
python3 stack.py "$template_id" > stack.json
aws cloudformation deploy --stack-name "$stack" --template-file stack.json --no-fail-on-empty-changeset \
  --parameter-overrides "ArtifactBucket=$bucket" "CodeKey=$code_key" "Owner=$owner" \
  "UiOrigin=https://$bucket.s3.us-east-1.amazonaws.com" "TokenHash=$hash" "TokenExpiresAt=$expiry" \
  "RdsThreshold=${RDS_THRESHOLD:-1}" "EksThreshold=${EKS_THRESHOLD:-1}" "SageMakerThreshold=${SAGEMAKER_THRESHOLD:-1}" "Ec2Threshold=$ec2_limit" "CostThresholdUsd=$cost_limit" \
  "InventoryRate=$rate" "ScheduleState=ENABLED" "CostScheduleState=ENABLED" \
  --tags Project=learner-lab-ops-dashboard "Owner=$owner"
aws cloudformation describe-stacks --stack-name "$stack" --query 'Stacks[0].Outputs' --output json > stack-outputs.json
api=$(python3 -c 'import json; print(next(o["OutputValue"] for o in json.load(open("stack-outputs.json")) if o["OutputKey"]=="ApiUrl"))')
sed "s|__API_URL__|$api|" index.html > dashboard.html
aws s3 cp dashboard.html "s3://$bucket/dashboard/index.html" --only-show-errors \
  --content-type 'text/html; charset=utf-8' --content-disposition inline --cache-control no-store
recipient=()
if [[ -n ${ALERT_EMAIL:-} ]]; then
  recipient=("Recipient=$ALERT_EMAIL")
elif ! aws cloudformation describe-stacks --stack-name "$email_stack" >/dev/null 2>&1; then
  echo 'Dashboard deployed without email. Set ALERT_EMAIL to enable notifications.'
  exit 0
fi
output() {
  python3 -c 'import json,sys; print(next(o["OutputValue"] for o in json.load(open("stack-outputs.json")) if o["OutputKey"]==sys.argv[1]))' "$1"
}
python3 email_stack.py > email-stack.json
aws cloudformation deploy --stack-name "$email_stack" --template-file email-stack.json --no-fail-on-empty-changeset \
  --parameter-overrides "InventoryName=$(output Inventory)" "SnapshotsName=$(output Snapshots)" \
  "CostName=$(output Cost)" "RdsThreshold=${RDS_THRESHOLD:-1}" "EksThreshold=${EKS_THRESHOLD:-1}" "SageMakerThreshold=${SAGEMAKER_THRESHOLD:-1}" "Ec2Threshold=$ec2_limit" "CostThresholdUsd=$cost_limit" "${recipient[@]}" \
  --tags Project=learner-lab-ops-dashboard "Owner=$owner"
printf 'Dashboard and email stack deployed. Confirm any new subscription in your inbox.\n'
