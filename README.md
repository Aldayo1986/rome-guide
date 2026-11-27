# City audio guides for children (Girona, Rome)

A web page that works without internet once downloaded. English and Spanish.

Add a place:
1. `python3 tools/write_with_scout.py <id> "<place name>"` (the writing rules are in BRIEF.md)
2. save one photo per section: `python3 -I tools/photos.py find "words" DIR`, then `use "File:..." images/<id>/<section>.jpg`
3. record: `~/scout-kokoro-test/venv/bin/python tools/voice.py`
4. add the id under its city in places.json, then `python3 -I tools/build.py && node tests/test_sw.js`
5. commit and push

Photos are from Wikimedia Commons; credits are in credits.json and on the page.
