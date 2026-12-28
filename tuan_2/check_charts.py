"""Read-only post-deployment check. Store a filtered API response, never credentials."""
import json
import os
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import boto3
from check_lab import MAIN, REGION, outputs


def main():
    root = Path(__file__).parent
    cfg = outputs(MAIN)
    token = (root / ".demo-token").read_text().strip()
    now = datetime.now(timezone.utc)
    params = dict(startDate=now.date()-timedelta(days=6), endDate=now.date()+timedelta(days=1), region=REGION)

    def read(**extra):
        req = Request(cfg["ApiUrl"]+"?"+urlencode({**params, **extra}), headers={"Authorization": "Bearer "+token})
        with urlopen(req, timeout=20) as response:
            assert response.status == 200
            return json.load(response)

    s3 = boto3.client("s3", region_name=REGION)
    obj = s3.get_object(Bucket=os.getenv("DASHBOARD_BUCKET","learner-lab-ops-dashboard-w1-2b7e1a"), Key="dashboard/index.html")
    html = obj["Body"].read()
    assert html == (root/"index.html").read_text().replace("__API_URL__", cfg["ApiUrl"]).encode()
    assert token.encode() not in html
    data = read()
    data["inventoryHistory"] = {}
    for source, view in data["inventory"].items():
        view.pop("lastAttempt", None)
        if view.get("alert"):
            view["alert"] = {"aboveThreshold": view["alert"]["aboveThreshold"]}
        page = read(history=1, source=source)["inventoryHistory"][source]
        assert len(page["snapshots"]) <= 100
        if page.get("truncated"):
            other = read(history=1, source=source, before=page["before"])["inventoryHistory"][source]
            assert other.get("before") != page["before"]
            print(source, "next page", len(other["snapshots"]))
        print(source, "first page", len(page["snapshots"]), view.get("data"))
        data["inventoryHistory"][source] = page
    for month in data["cost"].values():
        month.pop("lastAttempt", None)
    data["verified"] = dict(utc=now.isoformat(), account=boto3.client("sts").get_caller_identity()["Account"],
                            htmlSha256=hashlib.sha256(html).hexdigest(), **{k:str(v) for k,v in params.items()})
    Path("chart-result.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n")
    print("S3 HTML MATCH | API 200 | UTC", now.isoformat(), REGION)


if __name__ == "__main__":
    main()
