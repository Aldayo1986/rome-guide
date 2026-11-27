"""Sends one finished place back to Scout to correct what check.py reports. Usage: python3 fix_with_scout.py <id>"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/scout-project"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import scout_core as core                 # noqa: E402
from check import problems                # noqa: E402
from write_with_scout import extract      # noqa: E402

path = os.path.join(REPO, "content", sys.argv[1] + ".json")
data = json.load(open(path, encoding="utf-8"))
found = problems(data)
if not found:
    sys.exit("nothing to fix")
core.set_project_dir(core.new_chat_dir(os.path.expanduser("~")))
history = [{"role": "user", "parts": [{"text": "Correct ONLY these problems in the JSON below and change nothing else. Reply with the whole JSON object, nothing else.\n- "
                                       + "\n- ".join(found) + "\n\n" + json.dumps(data, ensure_ascii=False)}]}]
for attempt in range(5):
    answer = core.run_turn(history, lambda *a: None)
    new = extract(answer)
    left = problems(new) if new else ["no JSON"]
    if not left:
        json.dump(new, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        old = {s["id"]: s for s in data["sections"]}
        for s in new["sections"]:
            for lang in ("en", "es"):
                for key in ("title", "text"):
                    if s[key][lang] != old.get(s["id"], {}).get(key, {}).get(lang):
                        print("changed:", s["id"], key, lang)
        sys.exit(0)
    history.append({"role": "user", "parts": [{"text": "Still wrong: " + "; ".join(left)}]})
sys.exit("not fixed")
