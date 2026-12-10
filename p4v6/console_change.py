#!/usr/bin/env python3
"""console_change.py: LAB ONLY. Simulates a manual 'console' change on the local AWS emulator:
opens tcp/6379 to the internet on vetapp01-sg, as a vendor support session might."""
import boto3
kw = dict(endpoint_url="http://127.0.0.1:4566", region_name="us-east-1", aws_access_key_id="lab", aws_secret_access_key="lab")
ec2 = boto3.client("ec2", **kw)
sg = [g for g in ec2.describe_security_groups()["SecurityGroups"] if g["GroupName"] == "vetapp01-sg"][0]
ec2.authorize_security_group_ingress(GroupId=sg["GroupId"], IpPermissions=[{"IpProtocol": "tcp", "FromPort": 6379, "ToPort": 6379,
    "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "vendor support session"}]}])
print(f"console change: tcp/6379 opened to 0.0.0.0/0 on {sg['GroupId']} (vendor support session)")
