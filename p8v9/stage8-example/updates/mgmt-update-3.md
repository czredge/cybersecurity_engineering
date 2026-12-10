# Security incident update: client file accessed (INC-0043) · 5 November 2026, 3:25 pm

**This is a lab exercise. Everything below is simulated and fictional.**

**Summary:** On the evening of 4 November, someone used an administrator's login to get into our main server. They took a copy of one client file from our cloud backup and switched off cloud activity logging. We stopped their access within 13 minutes of detecting it, and the server is clean again. One risk remains open: we cannot yet confirm that the stolen cloud password no longer works.

**Business impact:**
- **Client data:** one file of October client names (personal data) was downloaded. We have no sign that other client data was taken. We can't rule it out for the hours cloud logging was off.
- **Operations:** no disruption. We chose targeted measures over shutting the server down, which would have stopped the file share and the appointment system.
- **Cost so far:** staff time only.

**What we need from you**
- **Decision by 6 November, 5 pm (Privacy lead):** whether the law requires us to notify clients or the regulator. The clock may have started when we became aware, at 7:40 pm on 4 November.

**What happens next**
- IT will make the block on the attacker's connection permanent by 6 November.
- We will confirm with the cloud provider that the old cloud password no longer works. Until then, we treat it as live.
- We watch for the attacker for 30 days.
- A lessons-learned meeting will follow.

**What we don't know yet:** how the attacker got the administrator's login, and whether they used the cloud in the hours logging was off.

Next update: 6 November, 12:30 pm, or sooner if anything changes. Contact: Security on-call.
