"""Offline verification from any directory, with Python and Node.js only."""
import json
import re
from urllib.parse import unquote, urlsplit
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def run(name, *args):
    response = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if response.returncode:
        sys.stderr.buffer.write(response.stdout)
        raise SystemExit(f"FAIL {name}")
    print("PASS", name)
    return response.stdout


def check_cost_evidence(main):
    """Check the recorded evidence offline, without invoking AWS or sending mail."""
    folder = ROOT / "tuan_4" / "evidence"
    data = json.loads((folder / "cost-integration-27-12.json").read_text(encoding="utf-8"))
    schedule = data["schedule"]
    rule = main["Resources"]["CostRule"]["Properties"]
    assert rule["ScheduleExpression"] == "cron(0 5 * * ? *)"
    assert schedule["dailyCronBeforeAndAfter"] == "cron(30 1 * * ? *)"
    assert schedule["daily0830VietnamVerified"] is False
    live = json.loads((folder / "week4-t08-live.json").read_text(encoding="utf-8"))
    history = live["evidence"]["Cost"]
    kms = json.loads((folder / "t08-kms.json").read_text(encoding="utf-8"))
    assert [s.replace("Z", "+00:00") for s in kms["window"]] == [live["start_utc"], live["end_utc"]]
    for name in ("Inventory", "Cost"):
        errors = sum(live["evidence"][name]["series"]["Errors"].values())
        assert kms["counts"][name] == dict(errors=errors, scpDenials=errors, sameMinute=errors)
    denied = sorted(kms["costDenialsByEventId"].values())
    assert len(denied) == 6 and len(set(denied)) == 6
    assert [t[:16] for t in denied[:3]] == sorted(
        t[:16] for t, n in history["series"]["Errors"].items() if n > 0)
    print("PASS T08 recorded KMS counts and Cost timestamps vs archived CloudWatch metrics")
    async_rows = json.loads((folder / "week4-t08-async.json").read_text(encoding="utf-8"))["metrics"]
    metrics = {r["Label"]: dict(zip(r["Timestamps"], r["Values"], strict=True))
               for r in async_rows if r["StatusCode"] == "Complete"}
    start = datetime.fromisoformat("2026-12-20T08:30:00+07:00").astimezone(timezone.utc)
    stamps = [(start + timedelta(minutes=m)).isoformat() for m in (0, 1, 3)]
    assert history["rule"] == {"state": "ENABLED", "schedule": schedule["dailyCronBeforeAndAfter"]}
    for metric in ("TriggeredRules", "Invocations"):
        assert history["rule_series"][metric][stamps[0]] == 1
    assert metrics["Cost.AsyncEventsReceived"][stamps[0]] == 1
    assert all(history["series"]["Errors"][stamp] == 1 for stamp in stamps)
    assert metrics["Cost.AsyncEventsDropped"][stamps[-1]] == 1
    print("PASS historical evidence consistency: 08:30 rule fired, Lambda errors and drop recorded")
    due = datetime.fromisoformat(schedule["versionKey"].split("#")[0].replace("Z", "+00:00"))
    observed = datetime.fromisoformat(schedule["observedAt"].replace("Z", "+00:00"))
    assert due.utcoffset() == timedelta(0) and due.second == due.microsecond == 0
    assert schedule["oneTimeCron"] == f"cron({due.minute} {due.hour} {due.day} {due.month} ? {due.year})"
    assert due.astimezone(timezone(timedelta(hours=7))).strftime("%Y-%m-%d %H:%M") == "2026-12-27 19:28"
    assert due <= observed < due + timedelta(minutes=1)
    assert (schedule["trigger"], schedule["logKind"], schedule["apiStatus"]) == ("aws.events", "cost_complete", 200)
    assert schedule["snapshotAndLatestVersionMatch"] and schedule["apiTimeAndAmountMatch"]
    limit = Decimal(main["Parameters"]["CostThresholdUsd"]["Default"])
    assert Decimal(schedule["monthUsd"]) < limit == schedule["thresholdUsd"]
    test = data["integration"]
    samples = test["samples"]
    assert [Decimal(row["usd"]) for row in samples] == [Decimal("9.99"), limit, Decimal("11")]
    assert [row["result"] for row in samples] == [
        "no threshold event", "cost_email_published", "cost_email_duplicate"
    ]
    assert test["thresholdEvents"] == 2 and test["monthlyLockMessageId"]
    assert set(test["evidence"]) == {"email-cost-10usd.jpg", "dashboard-ec2-cost.jpg"}
    for name in test["evidence"]:
        assert (folder / name).read_bytes().startswith(b"\xff\xd8\xff"), name
    cleanup = data["cleanup"]
    assert cleanup["academyLastObserved"] == "Terminated"
    assert cleanup["temporaryTableDeleted"] and cleanup["running"] == {"us-east-1": 0, "us-west-2": 0}
    for key in ("remainingProbeRules", "remainingProbeFunctions", "remainingProbeLogGroups"):
        assert cleanup[key] == 0, key
    print("PASS recorded one-time Cost schedule, threshold, screenshots and cleanup")


def check_links():
    files = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT
    ).decode().split("\0")
    paths = set(filter(None, files))
    checked = 0
    for name in sorted(paths):
        if not name.endswith(".md"):
            continue
        page = ROOT / name
        for link in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            dest = (page.parent / unquote(url.path)).resolve() if url.path else page
            key = dest.relative_to(ROOT).as_posix()
            assert (key in paths and dest.is_file()) or any(p.startswith(key + "/") for p in paths), (name, link)
            if url.fragment and dest.suffix == ".md":
                headings = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                anchors = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                assert unquote(url.fragment) in anchors, (name, link)
            checked += 1
    print("PASS internal Markdown links:", checked)


def check_final():
    folder = ROOT / "tuan_4" / "evidence"
    data = json.loads((folder / "final-aws-27-12.json").read_text(encoding="utf-8"))
    assert data["schedules"]["statesForBothRules"] == ["ENABLED", "DISABLED", "ENABLED"]
    assert data["schedules"]["targetsVerified"]
    assert len(data["templatesValidatedAndMatched"]) == 2 and len(data["lambdaSourcesMatched"]) == 4
    assert data["s3"] == dict(blockPublicAccessFlags=4, signed=200, unsigned=403, htmlMatches=True)
    api = data["api"]
    assert (api["missingParams"], api["invalidToken"]) == (400, 401)
    assert len(api["http200Ms"]) == 10 and min(api["http200Ms"]) > 0
    assert api["costPagesBefore"] == api["costPagesAfter"]
    assert [(s["running"], s["details"], s["apiMatches"]) for s in data["snapshots"]] == [(1, 1, True), (0, 0, True)]
    assert data["relay"]["hasMessageId"] and data["cost"]["apiMatches"]
    assert data["cleanup"]["running"] == {"us-east-1": 0, "us-west-2": 0}
    assert data["cleanup"]["academy"] == "Terminated"
    log = (folder / "local-tests-27-12.txt").read_text(encoding="utf-8")
    assert re.findall(r"Ran (\d+) tests", log) == ["9", "7", "5"]
    assert log.splitlines().count("OK") == 3 and "pass 4" in log and "fail 0" in log
    print("PASS archived AWS checks and 25-test transcript")


def check_charts():
    folder = ROOT / "tuan_4" / "evidence"
    data = json.loads((folder / "api-28-12.json").read_bytes())
    assert data["verified"]["region"] == data["region"] == "us-east-1"
    assert set(data["inventoryHistory"]) == {"EC2", "RDS", "SAGEMAKER", "EKS"}
    for source, page in data["inventoryHistory"].items():
        assert page["count"] == 94 and not page["truncated"]
        assert page["last"]["counts"] == data["inventory"][source]["data"]
        assert page["last"]["observedAt"] == data["inventory"][source]["observedAt"]
    assert len(data["inventory"]["EC2"]["instances"]) == 1
    assert data["cost"]["2026-12"]["thresholdUsd"] == "10"
    for name in ("aws28", "cleanup28", "cost28", "dashboard28", "end28", "gmail28",
                 "metrics28", "page143", "trail28"):
        assert (folder / (name + ".png")).read_bytes().startswith(b"\x89PNG")
    log = (folder / "local-tests-28-12.txt").read_text(encoding="utf-8")
    assert re.findall(r"Ran (\d+) tests", log) == ["10", "7", "6"]
    assert log.splitlines().count("OK") == 3 and "pass 6" in log and "fail 0" in log
    assert (folder / "cost-noon-28-12.png").read_bytes().startswith(b"\x89PNG")
    print("PASS chart samples, archived images and 29-test transcript")


if __name__ == "__main__":
    run("week 2 smoke + refresh x10", PY, "tuan_2/test_local.py")
    run("week 3 regression", PY, "tuan_3/test_local.py")
    run("dashboard", "node", "--test", "tuan_3/test_dashboard.mjs")
    run("notifications", PY, "tuan_4/test_notifications.py")
    run("Lab schedule controls (6 offline tests)", PY, "tuan_4/test_lab_schedules.py")
    run("email smoke defaults to dry run", PY, "tuan_2/test_email_aws.py")
    main = json.loads(run("main template", PY, "tuan_2/stack.py", "abcdef123456"))
    mail = json.loads(run("mail template", PY, "tuan_2/email_stack.py"))
    assert main["Parameters"]["TokenHash"]["NoEcho"]
    for name, key in (("Inventory", "ScheduleState"), ("Cost", "CostScheduleState")):
        assert main["Resources"][name + "Rule"]["Properties"]["State"] == {"Ref": key}
        assert name in main["Outputs"] and name + "Rule" in main["Outputs"]
    assert mail["Parameters"]["Recipient"]["NoEcho"]
    for name, default in (("Ec2Threshold", "1"), ("CostThresholdUsd", "10")):
        assert main["Parameters"][name] == mail["Parameters"][name]
        assert main["Parameters"][name]["Default"] == default
    resources = mail["Resources"]
    assert resources["DeliveryRetry"]["Properties"]["MaximumRetryAttempts"] == 2
    assert resources["Email"]["Properties"]["TopicArn"] == {"Ref":"Topic"}
    assert "cost_threshold" in resources["CostFilter"]["Properties"]["FilterPattern"]
    assert "INV#us-east-1#EC2" in resources["Filter"]["Properties"]["FilterPattern"]
    for path in (ROOT / "tuan_2").glob("*.py"):
        compile(path.read_bytes(), path.name, "exec")
    print("PASS stack parameters, filters, retry policy and source syntax")
    check_cost_evidence(main)
    check_final()
    check_charts()
    check_links()
    print(run("text secret patterns", PY, "tuan_4/check_secrets.py").decode().strip())
