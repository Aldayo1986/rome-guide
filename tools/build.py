"""Puts the places in places.json together into data.json and sw.js. Fails if any text, photo or recording is missing.
Usage: python3 -I tools/build.py"""
import hashlib
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(REPO, "tools"))
from check import problems   # noqa: E402

os.chdir(REPO)
files = {}


def asset(path):
    blob = open(path, "rb").read()
    url = f"{path}?v={hashlib.sha256(blob).hexdigest()[:10]}"
    files[url] = len(blob)
    return url


credits = json.load(open("credits.json", encoding="utf-8"))
places = []
cities = json.load(open("places.json", encoding="utf-8"))["cities"]
for city, pid in [(c["id"], p) for c in cities for p in c["places"]]:
    d = json.load(open(f"content/{pid}.json", encoding="utf-8"))
    bad = problems(d)
    if bad:
        sys.exit(f"{pid}: " + "; ".join(bad))
    sections = [{"id": s["id"], "title": s["title"], "text": s["text"], "image": asset(f"images/{pid}/{s['id']}.jpg"),
                 "audio": {l: asset(f"audio/{pid}/{s['id']}.{l}.mp3") for l in ("en", "es")}} for s in d["sections"]]
    places.append({"id": pid, "city": city, "name": d["name"], "image": sections[0]["image"], "sections": sections, "sources": d["sources"]})

used = {s["image"].split("?")[0] for p in places for s in p["sections"]}
data = {"cities": [{"id": c["id"], "name": c["name"], "image": asset(c["image"])} for c in cities], "places": places, "credits": [credits[i] for i in sorted(used)], "files": [{"url": u, "size": n} for u, n in files.items()]}
json.dump(data, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
version = hashlib.sha256(b"".join(open(f, "rb").read() for f in ("index.html", "style.css", "app.js", "data.json", "sw.template.js"))).hexdigest()[:10]
open("sw.js", "w").write(open("sw.template.js").read().replace("__VERSION__", version))
print(f"{len(cities)} cities, {len(places)} places, {len(files)} files, {sum(files.values()) / 1e6:.1f} MB")
