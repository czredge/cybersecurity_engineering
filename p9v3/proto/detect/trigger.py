#!/usr/bin/env python3
"""Registered lab test (P9V3-DET): stop the trail with a test key and print the event time. Re-enables logging afterwards."""
import boto3, datetime as dt, time
kw = dict(endpoint_url="http://127.0.0.1:4566", region_name="eu-west-2", aws_secret_access_key="lab")
s = boto3.client("cloudtrail", aws_access_key_id="AKIDLABSETUP0002", **kw)
try: s.create_trail(Name="p9v3-trail", S3BucketName="examplevet-backups-plain"); s.start_logging(Name="p9v3-trail")
except Exception: pass
t = boto3.client("cloudtrail", aws_access_key_id="AKIDLABTEST0009", **kw)
print(dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "event: StopLogging by AKIDLABTEST0009"); t.stop_logging(Name="p9v3-trail")
s.start_logging(Name="p9v3-trail")
