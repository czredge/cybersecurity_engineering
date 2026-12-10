# Runbook: nginx on lab-web01

## Restarting nginx
Test the configuration first with `sudo nginx -t`. If the test passes, reload with `sudo systemctl reload nginx`. Use restart only if reload fails.

## Website shows 502 Bad Gateway
A 502 means nginx is running but cannot reach the application behind it. Check that the app service is running with `systemctl status labapp`, and that it listens on 127.0.0.1:8080 with `ss -ltnp`. Then read `/var/log/nginx/error.log` for "connect() failed" lines.

## Certificates
The lab uses a self-signed certificate in /etc/nginx/ssl/. It is renewed by hand every 90 days; the next renewal is due 2026-12-15.
