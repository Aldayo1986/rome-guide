"""Refuses a place file that breaks the brief. Usage: python3 -I check.py content/colosseum.json"""
import json
import re
import sys


# The two words Scout tends to slip in when talking to the user: never in the guide. Only these two.
PET = re.compile(r"(?i)\b(love|babe)\b")


def problems(d):
    out = []
    if not isinstance(d, dict):
        return ["the reply is not a JSON object"]
    for key in ("id", "name", "sections", "sources"):
        if key not in d:
            out.append(f"missing key: {key}")
    if out:
        return out
    for lang in ("en", "es"):
        if not str(d["name"].get(lang, "")).strip():
            out.append(f"name.{lang} is empty")
    if not 3 <= len(d["sections"]) <= 10:
        out.append(f"need 3 to 10 sections, got {len(d['sections'])}")
    for lang in ("en", "es"):
        hit = PET.search(str(d["name"].get(lang, "")))
        if hit:
            out.append(f"name.{lang}: remove the word \"{hit.group(0)}\"")
    seen = set()
    for i, s in enumerate(d["sections"], 1):
        sid = str(s.get("id", ""))
        if not re.fullmatch(r"[a-z0-9-]{2,40}", sid) or sid in seen:
            out.append(f"section {i}: id must be unique lowercase letters, digits and hyphens")
        seen.add(sid)
        if not str(s.get("photo", "")).strip():
            out.append(f"section {i}: photo search words missing")
        for lang in ("en", "es"):
            title = str((s.get("title") or {}).get(lang, "")).strip()
            text = str((s.get("text") or {}).get(lang, "")).strip()
            where = f"section {i} ({lang})"
            if not title:
                out.append(f"{where}: title is empty")
            hit = PET.search(f"{title} . {text}")
            if hit:
                out.append(f"{where}: remove the word \"{hit.group(0)}\" (the words love and babe are banned, rephrase)")
            words = len(text.split())
            if not 70 <= words <= 170:
                out.append(f"{where}: {words} words, must be 70 to 170")
            long = [x for x in re.split(r"(?<=[.!?…])\s+", text) if len(x.split()) > 14]
            if long:
                out.append(f"{where}: sentence over 14 words: \"{long[0][:90]}\"")
            if "?" not in text:
                out.append(f"{where}: no question or thing to guess")
            if re.search(r"[*_#\[\]()<>{}]|\d|[\U0001F000-\U0001FAFF]", text):
                out.append(f"{where}: no digits, brackets, markdown or emojis (write numbers as words)")
            if re.search(r"(?i)\b(blood|bloody|kill|killed|kills|death|die|died|sangre|matar|mataban|muerte|morir|murieron)\b", text):
                out.append(f"{where}: no blood, killing or death")
    for i, s in enumerate(d["sections"], 1):
        es = " ".join(str((s.get(k) or {}).get("es", "")) for k in ("title", "text"))
        body = str((s.get("text") or {}).get("es", ""))
        if body.count("?") != body.count("¿"):
            out.append(f"section {i} (es): every question needs both ¿ and ?")
        bare = sorted(set(re.findall(r"(?i)\b(aqui|asi|tambien|dia|dias|rio|frio|musica|musicos|tunel|tuneles|espectaculo|pequeno|pequena|ninos|nino|montana|todavia|detras|despues|rapido|solia|habia|mantenia|subian|vendian|debio|solido|oceano|rapidamente|jovenes|arbol|leon|corazon|magico|subterraneas|diversion|atico)\b", es)))
        if bare:
            out.append(f"section {i} (es): missing accents or ñ in: {', '.join(bare)}")
        sentences = [x.strip().lower() for x in re.split(r"(?<=[.!?])\s+", str((s.get("text") or {}).get("en", "")))]
        if len(sentences) != len(set(sentences)):
            out.append(f"section {i} (en): a sentence is repeated")
    if len([u for u in d["sources"] if str(u).startswith("http")]) < 2:
        out.append("need at least 2 source addresses you actually read")
    return out


if __name__ == "__main__":
    found = problems(json.load(open(sys.argv[1], encoding="utf-8")))
    print("\n".join(found) if found else "OK")
    sys.exit(1 if found else 0)
