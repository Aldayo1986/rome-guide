"""Scout writes one place, in her own engine, from BRIEF.md. check.py's complaints go back to her until it passes.
The conversation is saved as a normal Scout chat. Usage: python3 write_with_scout.py <id> "<place name>" """
import json
import os
import re
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/scout-project"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import scout_core as core          # noqa: E402
from check import problems         # noqa: E402


def extract(answer):
    a, b = answer.find("{"), answer.rfind("}")
    return json.loads(answer[a:b + 1]) if a >= 0 and b > a else None


def merge(kept, new):
    """A reply holding only some sections replaces those sections in the last complete draft."""
    if not kept or not isinstance(new, dict) or "name" in new or not new.get("sections"):
        return new
    fixed = {s.get("id"): s for s in new["sections"]}
    return {**kept, "sections": [fixed.get(s.get("id"), s) for s in kept["sections"]]}


def main():
    pid, place = sys.argv[1], sys.argv[2]
    note = sys.argv[3] if len(sys.argv) > 3 else ""
    brief = open(os.path.join(REPO, "BRIEF.md"), encoding="utf-8").read()
    sid = core.new_session_id()
    work = core.new_chat_dir(os.path.expanduser("~"))
    core.set_project_dir(work)
    core.set_chat_allowed([])       # nothing risky is allowed: the default answer to a confirmation is no
    core.set_chat_id(sid)
    now = time.strftime("%Y-%m-%d %H:%M")
    history = [{"role": "user", "parts": [{"text": f"{brief}\n\nThe place: {place}\nThe id: {pid}\n{note}"}]}]
    reviewed = False
    kept = None          # the last complete draft: later fixes may send only the sections that were wrong
    for attempt in range(1, 15):
        answer = core.run_turn(history, lambda *a: print("  ", *a, flush=True))
        core.update_session(sid, {"title": f"Rome guide: {place}", "created": now, "updated": time.strftime("%Y-%m-%d %H:%M"),
                                  "history": history, "cwd": work})
        try:
            data = merge(kept, extract(answer))
            kept = data or kept
            found = problems(data) if data else ["no JSON object in the reply"]
        except (ValueError, AttributeError, TypeError) as e:
            data, found = None, [f"the reply is not valid JSON in the right shape: {e}"]
        print(f"attempt {attempt}: {len(found)} problem(s), model: {core.last_answer_tag()}", flush=True)
        if not found and not reviewed:
            reviewed = True
            history.append({"role": "user", "parts": [{"text": "Now be your own strict editor before this is recorded. Use web_search to check every fact; cut or replace anything you cannot confirm, any filler and anything repeated. Proofread the Spanish word by word as a teacher from Spain would (accents, ñ, ¿?, grammar, natural phrasing), then the English. Keep every rule of the brief. Send the whole corrected JSON object, nothing else."}]})
            continue
        if not found:
            print("written by:", core.last_answer_tag(), flush=True)
            data["id"] = pid
            with open(os.path.join(REPO, "content", pid + ".json"), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            print("WRITTEN", pid)
            return 0
        print("\n".join(found[:20]), flush=True)
        bad = sorted({int(m.group(1)) for m in (re.match(r"section (\d+)", f) for f in found) if m})
        if kept and bad and all(f.startswith("section ") for f in found):
            ids = ", ".join(kept["sections"][n - 1].get("id", "?") for n in bad[:4])
            ask = ('Not accepted. Rewrite ONLY these sections: ' + ids + '. Reply with one JSON object {"sections": [ ...only those sections, complete, same ids, both languages... ]}, '
                   'nothing else. Fix every point:\n- ' + "\n- ".join(f for f in found if int(re.match(r"section (\d+)", f).group(1)) in bad[:4]))
        else:
            ask = "Not accepted. Fix every point below and send the whole JSON object again, nothing else:\n- " + "\n- ".join(found[:25])
        history.append({"role": "user", "parts": [{"text": ask}]})
    print("NOT WRITTEN", pid)
    return 1


if __name__ == "__main__":
    sys.exit(main())
