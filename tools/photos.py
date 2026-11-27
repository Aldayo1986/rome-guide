"""Real photos from Wikimedia Commons, with author and licence. 
  python3 -I photos.py find "words" DIR        downloads up to 4 candidates and lists them
  python3 -I photos.py use "File:Name.jpg" images/x.jpg   saves that photo and records its credit in credits.json"""
import json
import os
import re
import subprocess
import sys
import urllib.parse

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php?"
UA = "audio-guide-builder/1.0"


def curl(url, out=None):
    args = ["/usr/bin/curl", "-sSfL", "--max-time", "40", "-A", UA, url] + (["-o", out] if out else [])
    return subprocess.run(args, capture_output=True, check=True).stdout


def info(params):
    q = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": "960"}
    q.update(params)
    pages = json.loads(curl(API + urllib.parse.urlencode(q))).get("query", {}).get("pages", {})
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        i = (p.get("imageinfo") or [{}])[0]
        m = i.get("extmetadata") or {}
        plain = lambda k: re.sub(r"<[^>]+>", "", (m.get(k) or {}).get("value", "")).strip()
        lic = plain("LicenseShortName")
        if i.get("thumburl") and re.match(r"(?i)(cc[ -]|cc0|public domain|pd)", lic):
            out.append({"file": p["title"], "thumb": i["thumburl"], "page": i.get("descriptionurl", ""), "author": plain("Artist")[:120] or "unknown", "license": lic})
    return out


if sys.argv[1] == "find":
    words, folder = sys.argv[2], sys.argv[3]
    os.makedirs(folder, exist_ok=True)
    found = info({"generator": "search", "gsrsearch": words + " filetype:bitmap", "gsrnamespace": "6", "gsrlimit": "12"})[:4]
    for n, f in enumerate(found, 1):
        curl(f["thumb"], os.path.join(folder, f"{n}.jpg"))
        print(n, "|", f["file"], "|", f["license"])
else:
    title, dest = sys.argv[2], sys.argv[3]
    f = info({"titles": title})[0]
    curl(f["thumb"], os.path.join(REPO, dest))
    path = os.path.join(REPO, "credits.json")
    credits = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    credits[dest] = {k: f[k] for k in ("file", "author", "license", "page")}
    json.dump(credits, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", dest, f["license"])
