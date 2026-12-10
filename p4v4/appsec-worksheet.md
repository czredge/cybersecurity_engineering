# Application security worksheet: identify and fix an exposed lab application secret

Lab only, on a disposable VM. All secrets in `booking-mini-flawed.bundle` are fictional and exist only for this exercise.
Needs: `python3-flask` (or `pip install flask`), `curl`, `gitleaks` 8.x, `pip-audit`, `git-filter-repo`.

```bash
git clone booking-mini-flawed.bundle booking-mini && cd booking-mini
python3 app.py &                          # flawed version on 127.0.0.1:5002
cd .. && ./attack_demo.sh                 # debug leak, forged admin cookie, SQL injection
gitleaks detect --source booking-mini -v                                  # default rules
gitleaks detect --source booking-mini -v -c gitleaks-examplevet.toml      # + ExampleVet rules
pip-audit -r booking-mini/requirements.txt --no-deps --disable-pip
# stop the app (find its PID with: ss -ltnp 'sport = :5002'), then fix, in order:
sudo ./rotate_secrets.sh                  # 1. new values, outside the repo (600, app user)
#                                           2. config.py reads env, refuses to start without; 3. remove /debug/config;
#                                           4. parameterize /search; 5. update requirements.txt; 6. .gitignore; commit
#                                           7. git filter-repo --replace-text <file of old values>; 8. install pre-commit
sudo -u bookingsvc ./booking-mini/run.sh &
./verify_fix.sh                           # aim for 8 passed
```

`booking-mini-fixed.bundle` is our finished version, if you get stuck. Real outputs from the video are in `outputs/`.

## 1. Inventory every copy of the secret

| Where | Found by | Can you remove it? | Does rotation make it harmless? |
|---|---|---|---|
| config.py (working tree) | | | |
| git history | | | |
| `__pycache__/*.pyc` | | | |
| the running app's memory / environment | | | |
| other clones, forks, CI caches, backups | | | |
| logs, error pages, chat messages | | | |

## 2. Order matters

Explain why rotation comes before history cleanup. What would happen if you cleaned history but didn't rotate?

## 3. Scanner tuning

Which of the three secrets did gitleaks' defaults miss, and why? What false positive did our custom rule create after the rewrite, and how was it fixed without hiding real findings?

## 4. Input and dependencies

Show the injection before and after. List the advisories pip-audit found (distinct IDs) and the versions you moved to. What did you test after upgrading?

## 5. Detection

The old payment key is revoked. Who would see an attempt to use it, and how would that reach you?
