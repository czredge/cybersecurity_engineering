# Cloud worksheet: review a cloud deployment for unnecessary exposure

**No real cloud account.** Everything runs against moto, a local AWS API emulator. The emulator doesn't enforce access policies, so this lab reviews configuration (as cloud security scanners do). Never point these files at a real account without changing the provider block and getting authorization.

Needs: `pip install "moto[server]" boto3 checkov`, OpenTofu (or Terraform) with the AWS provider.

```bash
moto_server -H 127.0.0.1 -p 4566 &          # local AWS API
export NO_PROXY=127.0.0.1                   # if you use a proxy
cd deploy && tofu init && tofu apply        # the deployment as first built
checkov -d . --compact --quiet | tee ../my-checkov-before.txt
cd .. && python3 cloud_review.py | tee my-review-before.txt     # expect 8 findings, 1 accepted
# fix deploy/main.tf yourself (main-fixed.tf is our version), then:
cd deploy && tofu plan && tofu apply && cd .. && python3 cloud_review.py   # aim for 0 findings
python3 console_change.py && python3 cloud_review.py && (cd deploy && tofu plan)
```

Real outputs from the video: `outputs/`.

## 1. Two reviews

| Exposure | Found by checkov? (rule) | Found by cloud_review.py? | Severity for ExampleVet | Fix |
|---|---|---|---|---|
| SSH open to the internet | | | | |
| Redis open to the internet | | | | |
| Public backup bucket | | | | |
| Wildcard S3 permissions | | | | |
| Long-lived access key | | | | |
| No audit log | | | | |

## 2. Exceptions

The site bucket is public on purpose. Write its exception: reason, owner, review date, and the condition that would end it (for example: client data found in it).

## 3. Triage the rest

Pick five of the remaining checkov findings after your fix. For each: do it, defer it, or accept it, and why (cost, value, risk).

## 4. Plan reading

In your plan, which resource must be replaced, and what's the operational impact? How would you schedule it?

## 5. What remains

IMDSv2, protecting the trail, and alerting: how would you know if someone stopped CloudTrail (T1685.002)?
