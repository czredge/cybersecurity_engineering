# Fault record: P1-V7

Record each fault on its own row. Write the command that revealed the cause, and paste the line of evidence it gave you.

| # | Symptom | Command that revealed the cause | Evidence | Fix | Verification |
| --- | --- | --- | --- | --- | --- |
| 1 | curl fails at once | `sudo tcpdump -i lo -n port 80` | SYN answered by reset (`Flags [R.]`) | Started nginx | `curl -I http://lab-web` returns 200 |
| 2 | | | | | |

## The ladder you followed

For each fault, tick the checks in the order you ran them.

- [ ] 1. Address: is the interface up, with an address? (`ip addr`)
- [ ] 2. Gateway: does it answer? (`ping -c 2 <gateway>`)
- [ ] 3. Name: does it resolve to the right address? (`getent hosts lab-web`)
- [ ] 4. Path: can you reach the address? (`ping`, `tracepath`)
- [ ] 5. Port: does it connect, and how does it fail? (`curl -I`, `sudo ss -ltnp`)
- [ ] 6. Packets: what's on the wire? (`sudo tcpdump -i lo -n port 80`)

The first check that fails tells you where to look.
