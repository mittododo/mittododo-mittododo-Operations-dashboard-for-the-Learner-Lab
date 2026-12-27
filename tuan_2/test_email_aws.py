"""Opt-in integration test. Sends one clearly marked TEST message to the confirmed recipient."""
import argparse
import os
from datetime import datetime, timezone


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--send", action="store_true", help="Send a test message to ALERT_EMAIL")
    if not parser.parse_args().send:
        print("Dry run. No messages sent. Use --send and set ALERT_EMAIL to the confirmed address.")
        return

    import boto3
    from check_lab import MAIN, MAIL, REGION, outputs

    expected = os.environ.get("ALERT_EMAIL", "").strip()
    if not expected:
        parser.error("Set ALERT_EMAIL to the confirmed destination")
    topic = outputs(MAIL)["EmailTopic"]
    sns = boto3.client("sns", region_name=REGION)
    page = sns.list_subscriptions_by_topic(TopicArn=topic)
    subs = page["Subscriptions"]
    if (page.get("NextToken") or len(subs) != 1 or subs[0]["Protocol"] != "email"
            or subs[0]["Endpoint"] != expected or not subs[0]["SubscriptionArn"].startswith("arn:")):
        parser.error("Expected only the confirmed matching email on this topic")

    os.environ.update(SNAPSHOTS=outputs(MAIN)["Snapshots"], EMAIL_TOPIC=topic, AWS_DEFAULT_REGION=REGION)
    from email_relay import publish_once

    day = datetime.now(timezone.utc).date().isoformat()
    key = {"PK": "TEST#COST#" + day, "SK": "EMAIL#MONTH"}
    title = "[TEST] AWS Learner Lab - Thu canh bao 10 USD"
    body = ("Đề tài 655. Mô phỏng chạm ngưỡng 10 USD. Đây là email kiểm thử, "
            "không phải chi phí thực tế. Không cần thao tác.")
    first, second = [publish_once(key, title, body, "TEST#" + day.replace("-", "")) for _ in range(2)]
    if second:
        raise RuntimeError("Unexpected duplicate SNS publish")
    print("First Message ID:", first or "already tested today", "Second call: suppressed")


if __name__ == "__main__":
    main()
