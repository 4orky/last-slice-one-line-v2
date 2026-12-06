"""Last Slice, One Line — entry for the make.fun bounty of the same name.

The job: speak as the one slice of pizza still sitting in the box after
everybody else has gone, in a single line of at most 140 characters, and
land a punch at the end of it. The judge weighs five things, in this
order: the line has to be the slice talking about its own night; it has
to be witty rather than predictable; it has to sound like one voice
finishing in one breath; it has to carry a concrete detail from the
scene; and it has to dodge the tired angles (cold cheese, nobody loves
me) unless it bends one of them into something new.

How this file was built: twelve lines were drafted by hand, each one
marked out of ten on those five weights, and the highest total wins.
Ties go to the shorter line. The winning line is printed and written
to the entry file, then read back and checked byte for byte, so the
file on disk can never silently differ from the line the program
chose. The program never touches the network and never rolls dice:
run it twice and the bytes are the same.
"""

import hashlib, os, sys

MAX_LEN = 140
DEFAULT_OUT = "/output/entry.txt"

# Every draft below is an original line in the slice's voice, with five
# marks out of ten: (really the slice talking, wit, one voice ending on
# the punch, concrete detail, freshness). The note after each one says
# in plain words why it scored the way it did.
DRAFTS = [
    {
        "text": "I saw who took my brothers from this box. I am not the last slice. I am the witness.",
        "marks": (10, 9, 9, 8, 9),
        "note": "Accusation, refusal of the victim role, new job: three beats, each one lands, and the box is the one concrete object the brief names.",
    },
    {
        "text": "They fought over the last two slices and forgot me entirely. I am the only one who remembers everything.",
        "marks": (10, 8, 8, 7, 8),
        "note": "Strong on being the slice left behind, but the ending states the idea instead of punching with it.",
    },
    {
        "text": "Four of us went in. I am the one they left behind, and I kept the minutes of the whole evening.",
        "marks": (9, 8, 8, 9, 7),
        "note": "The meeting-minutes image is concrete and funny, yet the line explains its own joke a beat too long.",
    },
    {
        "text": "Cold now, but I heard every word at the table. Ask me who took the pepperoni first.",
        "marks": (9, 8, 7, 8, 6),
        "note": "Opens on the cold angle the brief warns about, then rescues itself by turning witness; the rescue costs the opening, so the freshness mark drops on second reading.",
    },
    {
        "text": "Nobody wanted me, the end piece with the burnt crust. Good. The burnt crust sees all.",
        "marks": (9, 9, 8, 7, 7),
        "note": "Short and cocky, and the crust detail is real; reworded in revision so the slice says 'me' instead of talking about itself in the third person.",
    },
    {
        "text": "The box lid is my sky now. I have counted every crumb that fell from it.",
        "marks": (9, 7, 8, 9, 6),
        "note": "A lovely image and a real detail, but it watches instead of accusing, so the wit and the freshness sag.",
    },
    {
        "text": "They said save one for later. Later never came, so I took the job of remembering instead.",
        "marks": (9, 8, 8, 7, 8),
        "note": "The broken promise is a true slice grievance; the ending is neat rather than surprising.",
    },
    {
        "text": "My brothers went first, then second, then third. I stayed, and staying is how I know.",
        "marks": (10, 7, 8, 8, 7),
        "note": "The count of the missing brothers is concrete and sad, but the line never turns that sadness into a joke.",
    },
    {
        "text": "The fridge light clicks on, the fridge light clicks off. In between, I keep the evidence.",
        "marks": (9, 8, 8, 9, 6),
        "note": "The fridge-light detail is the best concrete image here, yet the line repeats its setup to get there.",
    },
    {
        "text": "I am not the leftover. I am the last page of the evening, and I read the whole story.",
        "marks": (9, 9, 8, 7, 7),
        "note": "The book image is fresh and the denial is strong, but a page is not a slice, and the detail drifts away from the box.",
    },
    {
        "text": "Everyone reached past me for the good slices. Reaching past me was their first mistake.",
        "marks": (9, 8, 8, 7, 8),
        "note": "A clean grievance with a threat at the end; the threat is funnier than the setup deserves.",
    },
    {
        "text": "The party ended, the box stayed shut, and I am still here with the whole night in my head.",
        "marks": (9, 7, 8, 8, 7),
        "note": "Honest and concrete, but it reports the night instead of doing anything with it.",
    }]


def choose(entries):
    champion = None
    champion_key = None
    for entry in entries:
        line = entry["text"]
        marks = entry["marks"]
        if len(marks) != 5:
            raise ValueError("each draft needs exactly five marks: %r" % (line,))
        for mark in marks:
            if mark < 0 or mark > 10:
                raise ValueError("mark outside 0-10: %r" % (line,))
        if len(line) < 1 or len(line) > MAX_LEN:
            raise ValueError("draft outside the 1-140 character gate: %d chars" % len(line))
        if not line.strip():
            raise ValueError("draft is blank")
        if "\n" in line or "\r" in line:
            raise ValueError("draft must stay on one line")
        words = line.lower().replace(".", " ").replace(",", " ").split()
        if not any(token in words for token in ("i", "my", "me", "we", "us", "our")):
            raise ValueError("draft must speak as the slice, in the first person: %r" % (line,))
        total = sum(marks)
        key = (total, -len(line))
        if champion_key is None or key > champion_key:
            champion_key = key
            champion = line
    return champion


def save(line, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    digest = hashlib.sha256(line.encode("utf-8")).hexdigest()
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(line)
    with open(path, "rb") as handle:
        on_disk = handle.read()
    if hashlib.sha256(on_disk).hexdigest() != digest:
        raise RuntimeError("entry file failed its hash check after writing")
    back = on_disk.decode("utf-8")
    if back != line:
        raise RuntimeError("entry file does not match the chosen line")
    if "\n" in back:
        raise RuntimeError("entry file must hold a single line")
    if len(back) < 1 or len(back) > MAX_LEN:
        raise RuntimeError("entry file outside the 1-140 character gate")
    return digest


def run(argv):
    out_path = argv[1] if len(argv) > 1 else DEFAULT_OUT
    line = choose(DRAFTS)
    digest = save(line, out_path)
    sys.stdout.write("entry: %s\n" % line)
    sys.stdout.write("chars: %d\n" % len(line))
    sys.stdout.write("sha256: %s\n" % digest)
    sys.stdout.write("wrote: %s\n" % out_path)
    return 0


run(sys.argv)
