# P1-V9 · Applications and Databases

Stage 1 · Systems Foundations · Lesson 9 of 98

*Click a button on a website and a request travels through three systems. Follow it from the browser to the app to the database.*

**Book and video:** chapter P1-V9 of [*Cybersecurity Engineering*](https://payhip.com/b/4TnLz) explains this lab and links to its video lesson.

## Goal

Follow a request from client to web server, and store and query data in a database.

## Before you start

Your lab VM with nginx running. Time: about 45 minutes, including the video.

## Files

This lab needs no files: you work with your own system and the commands below.

## Steps

**The web tier**

1. Request a page: `curl http://localhost/ -o /dev/null -w '%{http_code}\n'` prints `200`.
2. Find that request in the access log:

```
$ sudo tail -n 1 /var/log/nginx/access.log
127.0.0.1 - - [07/Dec/2026:10:15:02 -0500] "GET / HTTP/1.1" 200 615 "-" "curl/8.5.0"
```

   Read it as: client address, time, request, status, size, and client program. Your size and version may differ.

**The data tier**

3. Install SQLite and open a database: `sudo apt install -y sqlite3`, then `sqlite3 ~/shop.db`
4. Create a table, add two orders, and query them:

```
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, item TEXT, total REAL);
INSERT INTO orders (customer_id, item, total) VALUES (42, 'Dog food', 39.90);
INSERT INTO orders (customer_id, item, total) VALUES (7, 'Cat toy', 8.50);
SELECT * FROM orders WHERE customer_id = 42;
.quit
```

**Map it**

5. Draw the path: browser → web server → application → database.
6. Under each tier, write its log and one dependency, and what happens if that dependency fails. For example: web server, `/var/log/nginx/access.log`, depends on port 80; if another program holds the port, nginx won't start.

## You're done when

- [ ] You've found your own request in the access log.
- [ ] Your query returns customer 42's order.
- [ ] Your diagram lists a log and a dependency for each tier.

## If it doesn't work

- **`Permission denied` on the access log.** Use `sudo`. The log belongs to `www-data` and the `adm` group.
- **The log shows `HEAD` instead of `GET`.** You used `curl -I`, which sends a HEAD request. Drop `-I` to send a GET.

## Safety

Run this lab only in your own practice lab. The data, names, and addresses are fictional. Never point these files at systems you don't own or don't have written permission to test.
