# CIA worksheet: P3-V1

## The organization: ExampleVet (fictional)

A veterinary clinic with two sites. Six front-desk staff, eight vets and nurses, a practice manager, and a remote IT contractor.

- **Online booking site and records app** on one cloud server, `vetapp01`, with a PostgreSQL database of client records and treatment notes.
- **Client records:** names, phone numbers, email addresses, and pets. **Treatment notes:** medical history and doses.
- **A price list** in the app's configuration.
- **Nightly backups** to a cloud storage bucket.
- **Card payments** go through a provider's hosted page: ExampleVet never stores card data.

## Three losses, four questions

For each asset, consider three losses:

- **Disclosed** (confidentiality): someone who shouldn't see it, sees it.
- **Changed** (integrity): it's altered, without permission or by mistake.
- **Unavailable** (availability): nobody can use it when they need to.

For each loss, answer four questions:

1. **Who is affected?** Clients, staff, animals, the business, a partner.
2. **How bad?** Low, medium, or high, and why.
3. **How fast?** Does the harm start in minutes, hours, or weeks?
4. **How would we know?** What tells you it happened, if anything does?

## Worked example

| Asset | Loss | Who is affected | How bad | How fast | How we'd know |
| --- | --- | --- | --- | --- | --- |
| Client records | Disclosed | Clients; the clinic's reputation | High: names, addresses, phone numbers, payment history | Hours, once published | A client tells us, or a breach notice from a provider |
| Client records | Changed | Pets and vets | High: wrong allergies or doses can harm an animal | Immediately, at the next visit | Only if someone notices a mismatch: there's no integrity check today |
| Client records | Unavailable | Front desk and vets | Medium: appointments slow down, paper fallback | Within minutes | Staff report it straight away |

## Your three assets

| Asset | Loss | Who is affected | How bad | How fast | How we'd know |
| --- | --- | --- | --- | --- | --- |
| | Disclosed | | | | |
| | Changed | | | | |
| | Unavailable | | | | |
| | Disclosed | | | | |
| | Changed | | | | |
| | Unavailable | | | | |
| | Disclosed | | | | |
| | Changed | | | | |
| | Unavailable | | | | |

## Rank the nine losses

1. 
2. 
3. 

## Your top loss, for a clinic manager

Two sentences, no jargon, with a consequence they care about.

## Optional: the video's lab checks

Run these in your lab VM. Each shows one of the three losses on a small scale.

```bash
# Confidentiality: a permission change exposes a file
echo "client: Bella, allergies: penicillin" > ~/record.txt
chmod 600 ~/record.txt && ls -l ~/record.txt      # -rw------- : only you
chmod 644 ~/record.txt && ls -l ~/record.txt      # -rw-r--r-- : everyone on the system can read it

# Integrity: a hash detects a change
sha256sum ~/record.txt > ~/record.sha256
sed -i 's/penicillin/none/' ~/record.txt
sha256sum -c ~/record.sha256                       # record.txt: FAILED

# Availability: a stopped service
sudo systemctl stop nginx
curl -I http://localhost                           # fails: nothing is listening
sudo systemctl start nginx && curl -I http://localhost

rm ~/record.txt ~/record.sha256                    # clean up
```
