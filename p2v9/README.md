# P2-V9 · How AI Works

Stage 2 · Automation and AI · Lesson 21 of 98

*AI is not one thing. See the difference between AI that sorts data and AI that writes text, and why it matters at work.*

**Book and video:** chapter P2-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare a classification model with a text generator on the same log lines.

## Before you start

Your lab VM, and access to an AI assistant. Time: about 45 minutes, including the video.

## Files

In this folder:

- `__pycache__/classify_logs.cpython-313.pyc`
- `classify_logs.py`

## Steps

1. Install scikit-learn: `sudo apt install -y python3-sklearn`.
2. Run the classifier:

```
$ python3 classify_logs.py
accuracy 1.00   (450 training lines, 150 test lines)
suspicious 0.95  sshd[2211]: Failed password for invalid user deploy ...
benign     0.91  sshd[2214]: Accepted publickey for alice ...
benign     0.58  kernel: [ 812.441] e1000 ... NIC Link is Up ...
```

   Record the accuracy, and the label and confidence for each new line.
3. Add three log lines of your own, as the README shows, including one unlike anything in the training data. Run it again, and note what happens to that line.
4. Ask an AI assistant to label the same lines as benign or suspicious, and to explain why.
5. Compare: which was easier to check, which explained itself better, and where each could be wrong.

## About this kit

`classify_logs.py` generates its own training data, so it needs no other files. To add your own lines (step 3), append them to the `NEW_LINES` list near the top:

```
NEW_LINES = [
    ...
    "sshd[2301]: Accepted password for bob from 10.0.2.2 port 50610 ssh2",
    "sudo: dave : TTY=pts/2 ; PWD=/home/dave ; USER=root ; COMMAND=/usr/bin/cat /etc/shadow",
    "postfix/smtpd[901]: connect from unknown[192.0.2.10]",
]
```

The data and the split use a fixed seed (`SEED = 17`), so the first run prints exactly the numbers in the book. Changing `NEW_LINES` doesn't change them; changing `SEED` or the generator does.

## You're done when

- [ ] You've recorded the classifier's labels and confidences, before and after your lines.
- [ ] You've written a short comparison of the two approaches.

## If it doesn't work

- **`ModuleNotFoundError: sklearn`.** Install `python3-sklearn`, or use `pip install scikit-learn` in a virtual environment.
- **Your numbers differ from the book's.** The script uses a fixed seed, so they should match until you add lines. Check that you ran the kit's version.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
