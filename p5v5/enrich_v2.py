"""enrich_v2.py: enrich.py with the user-agent rules fixed after labelled-sample validation:
crawler markers are checked BEFORE the Mozilla prefix (most crawlers and many scanners send Mozilla/5.0)."""
import re
import enrich as v1
from enrich import *      # noqa
CRAWLER = re.compile(r"bot\b|crawler|spider", re.I)
def ua_class(ua):
    if not ua: return None
    if CRAWLER.search(ua): return "crawler"
    for prefix, cls in (("python-requests/", "script"), ("Go-http-client/", "script"), ("curl/", "cli-tool"), ("Wget/", "cli-tool"), ("Boto3/", "sdk")):
        if ua.startswith(prefix): return cls
    if ua.startswith("Mozilla/5.0") and re.search(r"(Chrome|Firefox|Safari|Edg)/\d", ua): return "browser"
    if ua == "Mozilla/5.0 (clinic-pc)": return "browser"                      # the clinic's known kiosk browser string (from inventory)
    return "unknown"
v1.ua_class = ua_class
