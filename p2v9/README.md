# P2-V9 · How AI Works

Stage 2 · Automation and AI · Lesson 21 of 98

*AI is not one thing. See the difference between AI that sorts data and AI that writes text, and why it matters at work.*

**Book and video:** chapter P2-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Compare a classification model with a text generator on the same log lines.

## Before you start

Your lab VM, and access to an AI assistant. Time: about 45 minutes, including the video.

## Files

The lab uses these files. Some come with this folder; others you create as you work through the steps.

- `classify_logs.py`

<!-- Maintainers: the book mentions the files above. Add the ones the kit provides, and list any extra files here. -->

## Steps

1. Install scikit-learn: `sudo apt install -y python3-sklearn`.
2. Run the classifier:

```
$ python3 classify_logs.py
accuracy 1.00
suspicious 0.95 ...
benign     0.91 ...
benign     0.58 ...
```

   Record the accuracy, and the label and confidence for each new line.
3. Add three log lines of your own, as the README shows, including one unlike anything in the training data. Run it again, and note what happens to that line.
4. Ask an AI assistant to label the same lines as benign or suspicious, and to explain why.
5. Compare: which was easier to check, which explained itself better, and where each could be wrong.

## You're done when

- [ ] You've recorded the classifier's labels and confidences, before and after your lines.
- [ ] You've written a short comparison of the two approaches.

## If it doesn't work

- **`ModuleNotFoundError: sklearn`.** Install `python3-sklearn`, or use `pip install scikit-learn` in a virtual environment.
- **Your numbers differ from the book's.** The script uses a fixed seed, so they should match until you add lines. Check that you ran the kit's version.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
