"""Characterize the Moto EC2 report with a local client fixture."""

from contextlib import redirect_stdout
from copy import deepcopy
import importlib.util
from io import StringIO
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch


def load_script(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Ec2ReportTests(unittest.TestCase):
    def setUp(self):
        handler = load_script("awstesting.awsHandler", "awsHandler.py")
        package = ModuleType("awstesting")
        package.awsHandler = handler
        with patch.dict(sys.modules, {
            "awstesting": package,
            "awstesting.awsHandler": handler,
            "boto3": Mock(),
            "boto": ModuleType("boto"),
            "boto.sqs": ModuleType("boto.sqs"),
            "boto.s3.key": SimpleNamespace(Key=Mock()),
            "moto": SimpleNamespace(mock_ec2=lambda function: function,
                                    mock_s3=lambda function: function),
        }):
            self.tester = load_script("aws_tester", "awsTester.py")

    def check_report(self, instances, expected):
        response = {"Reservations": [{"Instances": instances}]}
        client = Mock()
        client.describe_instances.return_value = deepcopy(response)
        output = StringIO()
        with redirect_stdout(output):
            actual = self.tester.test_create_ec2(client)
        print(f"instance_ids={[item['InstanceId'] for item in instances]!r} "
              f"expected={expected!r} actual={actual!r}")
        self.assertEqual(actual, expected)
        self.assertEqual(output.getvalue(), "".join(f"{item}\n" for item in instances))
        self.assertEqual(client.mock_calls, [
            call.run_instances(ImageId="ami-123", MinCount=100, MaxCount=100),
            call.describe_instances(),
        ])
        self.assertEqual(client.describe_instances.return_value, response)

    def test_empty_instance_list(self):
        self.check_report([], "ec2 not created ")

    def test_one_instance_short(self):
        instances = [{"InstanceId": f"i-{index:03d}"} for index in range(99)]
        self.check_report(instances, "ec2 not created ")

    def test_all_requested_instances(self):
        instances = [{"InstanceId": f"i-{index:03d}"} for index in range(100)]
        self.check_report(instances, "ec2 created successfully Insatnce ID = i-000")

    def test_one_extra_instance(self):
        instances = [{"InstanceId": f"i-{index:03d}"} for index in range(101)]
        self.check_report(instances, "ec2 not created ")
