# P1-V2 · What Happens When You Run a Program

Stage 1 · Systems Foundations · Lesson 2 of 98

*Double-click an icon and a dozen things happen in under a second. Watch a program go from a file on disk to a running process, step by step.*

**Book and video:** chapter P1-V2 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Start a program, watch it run, then stop it and confirm it's gone.

## Before you start

Any computer you own. Time: about 30 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

**On Linux**

1. Start a harmless program in the background. The shell prints its job number and PID:

```
$ sleep 300 &
[1] 4321
```

2. Show its details. Replace `4321` with your own PID:

```
$ ps -o pid,ppid,user,rss,etime,cmd -p 4321
    PID    PPID USER       RSS     ELAPSED CMD
   4321    4210 alice     1920       00:12 sleep 300
```

   `PPID` is the parent's PID and `RSS` is the memory in use, in kilobytes.
3. Find the parent: `ps -o pid,cmd -p 4210`. It should be your shell, such as `bash`.
4. Watch it live with `top -p 4321`. Press **q** to quit.
5. Stop it with `kill 4321`. Then run `ps -p 4321` again: only the header line comes back, so the process is gone.

**On Windows**

1. Start Notepad. In Task Manager, open **Details** and find `notepad.exe`. Note its PID, user name, and memory.
2. Find its parent in PowerShell:

```
Get-CimInstance Win32_Process -Filter "Name='notepad.exe'" |
  Select-Object ProcessId, ParentProcessId, Name
```

3. Stop it with `Stop-Process -Id <PID>`. Then run `Get-Process -Id <PID>`; an error means it's gone.

## You're done when

- [ ] You've recorded the program's name, PID, parent, user, and memory use.
- [ ] You've stopped it, and have evidence that it's gone.

## If it doesn't work

- **`ps` shows nothing for your PID.** `sleep 300` ends by itself after five minutes. Start it again.
- **`kill: No such process`.** Check the PID. Use the one your shell printed, not the one in the example.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
