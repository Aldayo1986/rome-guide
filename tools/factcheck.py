"""A second, different model checks one place against web sources. Writes notes/<id>.json:
{"checked_by": "...", "notes": [{"section": "id", "problem": "...", "evidence": "https://..."}]}
Usage: python3 factcheck.py <id> [index]"""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/scout-project"))
import scout_core as core        # noqa: E402,F401  (sets up keys and tools)
import scout_engines as engines  # noqa: E402

SYSTEM = """You are a strict fact checker and editor for a city audio guide (Rome or Girona) for a six-year-old (English and Spanish from Spain).
Use web_search to check the factual claims. Report ONLY real problems:
- a claim that is false, doubtful, or that you could not confirm (say what the sources say);
- something the child is asked to look at that a visitor cannot actually see there;
- words or ideas too hard for a six-year-old, dull listing, filler or repetition;
- wrong or unnatural grammar in either language, or the two languages saying different facts.
Reply with ONE JSON object and nothing else: {"notes": [{"section": "<section id>", "problem": "...", "evidence": "<address or empty>"}]}
An empty list means it is good."""

pid = sys.argv[1]
index = int(sys.argv[2]) if len(sys.argv) > 2 else 0
data = json.load(open(os.path.join(REPO, "content", pid + ".json"), encoding="utf-8"))
task = json.dumps({"place": data["name"]["en"], "sections": [{k: s[k] for k in ("id", "title", "text")} for s in data["sections"]]}, ensure_ascii=False)
for attempt in range(4):
    name, text = engines.run_council_member(index + attempt, task, SYSTEM, prefer=("NVIDIA", "Gemini", "Groq", "Mistral", "Cohere")[attempt:])
    a, b = text.find("{"), text.rfind("}")
    try:
        notes = json.loads(text[a:b + 1])["notes"]
    except (ValueError, KeyError, TypeError):
        print("no usable answer from", name, text[:150], flush=True)
        continue
    os.makedirs(os.path.join(REPO, "notes"), exist_ok=True)
    json.dump({"checked_by": name, "notes": notes}, open(os.path.join(REPO, "notes", pid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(pid, "checked by", name, "-", len(notes), "note(s)")
    sys.exit(0)
sys.exit(f"{pid}: not checked")
