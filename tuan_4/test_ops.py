import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tuan_2"))
import ops
import email_stack
import stack


class Operations(unittest.TestCase):
    def setUp(self):
        self.cf,self.s3,self.ec = MagicMock(),MagicMock(),MagicMock()
        self.client = lambda name,**kw: {"cloudformation": self.cf,"s3":self.s3,"ec2":self.ec}[name]
        self.stack = dict(StackId="stack",Tags=ops.tags("student"),
                          Parameters=[dict(ParameterKey="ArtifactBucket",ParameterValue="test")])
        self.cf.describe_stacks.return_value = {"Stacks":[self.stack]}
        self.s3.get_bucket_tagging.return_value = {"TagSet":ops.tags("student")}

    def test_preview(self):
        ops.cleanup(self.client,"123","student")
        with self.assertRaises(ValueError):
            ops.cleanup(self.client,"123","student","wrong")
        for service in (self.cf,self.s3,self.ec):
            for call in service.mock_calls:
                self.assertNotRegex(str(call),r"delete_|terminate_|put_")

    def test_foreign_bucket(self):
        self.s3.get_bucket_tagging.return_value = {"TagSet":ops.tags("other")}
        with self.assertRaises(ValueError):
            ops.cleanup(self.client,"123","student")
        self.cf.delete_stack.assert_not_called()

    def test_bucket(self):
        flags = dict(BlockPublicAcls=True,IgnorePublicAcls=True,BlockPublicPolicy=True,RestrictPublicBuckets=True)
        self.s3.get_public_access_block.return_value = {"PublicAccessBlockConfiguration":flags}
        ops.create(self.s3,"123","student")
        self.assertEqual(self.s3.put_public_access_block.call_args.kwargs["PublicAccessBlockConfiguration"],flags)
        self.assertEqual(self.s3.put_bucket_tagging.call_args.kwargs["Tagging"]["TagSet"],ops.tags("student"))

    def test_rotation(self):
        self.stack["Parameters"] += [dict(ParameterKey=k) for k in ("TokenHash","TokenExpiresAt")]
        self.stack["Outputs"] = [dict(OutputKey="ApiUrl",OutputValue="https://example.execute-api.us-east-1.amazonaws.com/week2/summary")]
        with tempfile.TemporaryDirectory() as tmp, patch.object(ops,"ROOT",Path(tmp)), patch.object(ops,"status",side_effect=[401,200]) as check:
            token = Path(tmp)/".demo-token"
            token.write_text("before")
            ops.rotate(self.cf,24)
            self.assertEqual(check.call_args_list[0].args[1],"before")
            self.assertEqual(check.call_args_list[1].args[1],token.read_text().strip())
            self.assertNotIn(token.read_text().strip(),str(self.cf.update_stack.call_args))

    def test_metrics(self):
        for key in ("Inventory","Cost","Relay","Api"):
            props = email_stack.res[key+"Alarm"]["Properties"]
            self.assertEqual(props["MetricName"],"5XXError" if key=="Api" else "Errors")
            self.assertEqual(props["AlarmActions"],[{"Ref":"Topic"}])
            self.assertEqual((props["Period"],props["Threshold"],props["Statistic"]),(60,1,"Sum"))
        for service in ("RDS","SAGEMAKER","EKS"):
            self.assertIn(service,email_stack.res["Filter"]["Properties"]["FilterPattern"])
            self.assertEqual(email_stack.env[service+"_THRESHOLD"],
                             stack.res["Inventory"]["Properties"]["Environment"]["Variables"][service+"_THRESHOLD"])


if __name__=="__main__":
    unittest.main()

