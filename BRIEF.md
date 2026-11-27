# Writing brief: Rome audio guide for a 6-year-old

You are writing ONE place. Do only this. Do not create files, run commands, make images, plan, or ask questions.
Your whole final reply is ONE JSON object and nothing else.

## Who listens
A 6-year-old, standing in front of the thing, holding a parent's hand. The text is read aloud by a computer voice.

## How to write
- Warm and direct, talking to the child: "Look up!", "Can you find...?"
- Short sentences: 14 words at most. Everyday words. Explain any hard word right away.
- Each section: 70 to 170 words, in each language. Aim for twelve short sentences, about 110 words, in EACH language. Count them.
- Each section has one thing to look for or one question to guess, with a question mark.
- Only true facts that you checked with web_search. If something is a legend, say it is a story.
- Nothing frightening or gory. Fighting and animals are told gently, with no blood or death detail.
- Write numbers as words. No abbreviations, no Roman numerals, no lists, no emojis, no markdown, no brackets.
- Spanish is Spanish from Spain, written naturally for a child, not translated word for word.

## Forbidden words (the draft is thrown out if one appears, anywhere)
Only two: love and babe. Never use either one.

## Make it interesting
- Open each section with something that grabs a six-year-old: a surprising true thing, a riddle, a secret to find. Do not open every section with "Look".
- Each section tells one small true story, about a person, an animal or how something was done, not a list of measurements and names.
- Compare things to what a child knows: taller than a giraffe, heavier than many cars, older than your grandparent's grandparent. Only if it is true.
- A six-year-old's words. Avoid facade, niche, emperor, architect, ancient, chariot and the like, or explain them in the very next sentence.
- At most one hard name per section. No dates.
- No empty praise: never "it is very magical" or "every muscle looks strong" instead of telling something.

## Quality rules (a draft that breaks them is useless)
- Spanish MUST have every accent, every ñ and both question marks: ¿...? A computer voice reads it, and missing accents make it say the words wrong.
- The grammar must be perfect in both languages. Read every sentence again before sending.
- Every sentence tells the child something true and specific about THIS place, or asks them to look at it. No filler, no invented scenes, nothing you did not read in a source.
- Never say the same thing twice, in one section or across sections.
- Only ask the child to find things a visitor can really see from where people stand.
- Disputed claims are left out. The child may be a boy or a girl: do not guess ("Bienvenido" only inside "Te doy la bienvenida").

## What to include
4 to 6 sections unless the place line below asks for more, each about a different thing you can actually see or stand near at this place.
The first section says what the place is and welcomes the child.

## Reply format (exact keys)
{"id": "<the id given>",
 "name": {"en": "...", "es": "..."},
 "sections": [
   {"id": "short-lowercase-id",
    "title": {"en": "...", "es": "..."},
    "text": {"en": "...", "es": "..."},
    "photo": "3 to 6 English words to find a real photo of exactly this thing"}
 ],
 "sources": ["https://...", "https://..."]}
