# ExampleVet 2027 plan: business brief (FICTIONAL, for the P9-V1 lab)

ExampleVet runs two veterinary clinics (Northside, Riverside), 28 staff including 6 vets, about 120 appointments a day.
The clinics answer emergency calls overnight. On **1 March 2027** it opens a third clinic (Eastgate) and launches:
- **online booking with a deposit** (card payment through the payment provider);
- **"Ask ExampleVet"**, an AI assistant on the booking site that answers general questions and moves a client's own appointments.

Security budget for 2027: **$18,000**, plus the existing IT supplier contract (N12).
Systems today are the Stage 4 environment: booking app (cloud VM), clinic file server (clinical records, treatment notes, invoices, exports),
admin path via bastion with TOTP, backups to a cloud bucket, partner SMS reminders. Stage 8 handled INC-0043 on this estate.
Average appointment value $85 [assumed]. Opening hours 08:00–18:00, plus overnight emergency calls.
