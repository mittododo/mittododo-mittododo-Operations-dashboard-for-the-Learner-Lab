"""Offline schedule tests. No AWS credentials or requests."""
import unittest
from unittest.mock import Mock

from lab_schedules import manage


class Schedules(unittest.TestCase):
    def setUp(self):
        self.cf, self.events = Mock(), Mock()
        self.states = {"Inventory": "ENABLED", "Cost": "ENABLED"}
        self.cf.describe_stacks.side_effect = self.describe
        self.events.describe_rule.side_effect = lambda Name: {
            "State": self.states[Name],
            "ScheduleExpression": "rate(15 minutes)" if Name == "Inventory" else "cron(30 1 * * ? *)"}
        self.events.list_targets_by_rule.side_effect = lambda Rule: {
            "Targets": [{"Arn": "arn:aws:lambda:us-east-1:123:function:" + Rule}]}

    def describe(self, StackName):
        params = dict(ScheduleState=self.states["Inventory"], CostScheduleState=self.states["Cost"],
                      TokenHash="****", InventoryRate="rate(15 minutes)", CostThresholdUsd="10")
        return {"Stacks": [{"StackId": "stack-id", "StackStatus": "UPDATE_COMPLETE",
                "Parameters": [{"ParameterKey": k, "ParameterValue": v} for k, v in params.items()],
                "Outputs": [{"OutputKey": k + suffix, "OutputValue": k}
                            for k in self.states for suffix in ("", "Rule")]}]}

    def test_read_only(self):
        manage(self.cf, self.events)
        manage(self.cf, self.events, "pause")
        manage(self.cf, self.events, "resume", True)
        self.cf.update_stack.assert_not_called()

    def test_round_trip(self):
        for action, expected in [("pause", "DISABLED"), ("resume", "ENABLED")]:
            waiter = self.cf.get_waiter.return_value
            waiter.wait.side_effect = lambda **kw: self.states.update(Inventory=expected, Cost=expected)
            manage(self.cf, self.events, action, True)
            args = self.cf.update_stack.call_args.kwargs
            self.assertTrue(args["UsePreviousTemplate"])
            self.assertEqual(args["StackName"], "stack-id")
            self.assertEqual(len(args["Parameters"]), 5)
            for item in args["Parameters"]:
                key = item["ParameterKey"]
                if key in ("ScheduleState", "CostScheduleState"):
                    self.assertEqual(item["ParameterValue"], expected)
                else:
                    self.assertEqual(item, {"ParameterKey": key, "UsePreviousValue": True})

    def test_mixed(self):
        self.states["Cost"] = "DISABLED"
        with self.assertRaises(RuntimeError):
            manage(self.cf, self.events, "pause", True)
        self.cf.update_stack.assert_not_called()

    def test_wrong_target(self):
        self.events.list_targets_by_rule.side_effect = None
        self.events.list_targets_by_rule.return_value = {"Targets": [{"Arn": "other"}]}
        with self.assertRaises(RuntimeError):
            manage(self.cf, self.events, "pause", True)
        self.cf.update_stack.assert_not_called()

    def test_no_false_success(self):
        with self.assertRaisesRegex(RuntimeError, "not confirmed"):
            manage(self.cf, self.events, "pause", True)


if __name__ == "__main__":
    unittest.main()
