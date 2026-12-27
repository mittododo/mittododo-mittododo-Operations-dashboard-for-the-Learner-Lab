"""Offline verification from any directory, with Python and Node.js only."""
import json
import subprocess
import sys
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


if __name__ == "__main__":
    run("week 2 smoke + refresh x10", PY, "tuan_2/test_local.py")
    run("week 3 regression", PY, "tuan_3/test_local.py")
    run("dashboard", "node", "--test", "tuan_3/test_dashboard.mjs")
    run("notifications", PY, "tuan_4/test_notifications.py")
    run("email smoke defaults to dry run", PY, "tuan_2/test_email_aws.py")
    main = json.loads(run("main template", PY, "tuan_2/stack.py", "abcdef123456"))
    mail = json.loads(run("mail template", PY, "tuan_2/email_stack.py"))
    assert main["Parameters"]["TokenHash"]["NoEcho"]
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
    print(run("text secret patterns", PY, "tuan_4/check_secrets.py").decode().strip())
