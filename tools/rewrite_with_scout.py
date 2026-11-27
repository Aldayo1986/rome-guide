"""Scout rewrites the sections named in notes/<id>.json. Only those sections change; check.py must pass.
Usage: python3 rewrite_with_scout.py <id>"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/scout-project"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import scout_core as core                          # noqa: E402
from check import problems                         # noqa: E402
from write_with_scout import extract, merge        # noqa: E402

pid = sys.argv[1]
path = os.path.join(REPO, "content", pid + ".json")
data = json.load(open(path, encoding="utf-8"))
notes = json.load(open(os.path.join(REPO, "notes", pid + ".json"), encoding="utf-8"))["notes"]
ids = [s["id"] for s in data["sections"] if any(n.get("section") == s["id"] for n in notes)]
if not ids:
    sys.exit(0)
brief = open(os.path.join(REPO, "BRIEF.md"), encoding="utf-8").read()
core.set_project_dir(core.new_chat_dir(os.path.expanduser("~")))
done = 0
for i in range(0, len(ids), 3):              # a few sections at a time, so the reply stays whole
    part = ids[i:i + 3]
    ask = (brief + "\n\nAn editor found problems in sections you wrote. Rewrite ONLY these sections: " + ", ".join(part)
           + '. Check doubtful facts with web_search; leave out what you cannot confirm. Reply with ONE JSON object {"sections": [ ...those sections, complete, same ids and photo words... ]} and nothing else.'
           + "\n\nProblems:\n" + "\n".join(f"- {n['section']}: {n['problem']}" for n in notes if n.get("section") in part)
           + "\n\nThe sections as they are:\n" + json.dumps([s for s in data["sections"] if s["id"] in part], ensure_ascii=False))
    history = [{"role": "user", "parts": [{"text": ask}]}]
    for attempt in range(5):
        answer = core.run_turn(history, lambda *a: None)
        try:
            got = extract(answer)
            got = {"sections": [s for s in got["sections"] if s.get("id") in part]}
            new = merge(data, got)
            left = problems(new)
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            left = [f"not valid JSON: {e}"]
        if not left:
            data, done = new, done + len(got["sections"])
            json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            break
        history.append({"role": "user", "parts": [{"text": "Not accepted, send those sections again:\n- " + "\n- ".join(left[:15])}]})
    else:
        print(pid, "could not rewrite:", ", ".join(part), flush=True)
print(pid, "rewritten sections:", done, "of", len(ids))
