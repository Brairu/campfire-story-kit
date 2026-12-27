#!/usr/bin/env python3
"""Measures rhythm, repetition and dialogue in a piece of English fiction.

Usage:
  python measure_fiction.py scene.md
  python measure_fiction.py after.md --compare before.md
  python measure_fiction.py scene.docx --json
  cat scene.txt | python measure_fiction.py -

Reads .txt, .md and .docx. Standard library only, and it never changes the file.
Dialogue may be in double quotes, single quotes, opening dashes, or script form (Name: line).
The numbers show where to look. They don't prove who wrote a text or whether it is good.
"""
import argparse
import json
import re
import statistics as st
import sys
import zipfile
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET

WORD = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-'’][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*")
ABBREV = re.compile(r"\b(Mr|Mrs|Ms|Dr|Prof|St|Sr|Jr|Lt|Sgt|Capt|Rev|vs|etc|No)\.(?=\s)")
DASH = "—–"
LABELS = {"camera", "sound", "action", "scene", "scenes", "costume", "costumes", "wardrobe", "lines", "summary", "light",
          "lighting", "music", "note", "notes", "hook", "part", "chapter", "location", "place", "time", "title", "int", "ext",
          "objects", "props", "characters", "opens", "closes", "cut to", "fade in", "fade out", "warning", "ps"}
EMPTY = set("""a an the of in on at to for from by with without and or but if so as than then that this these those it its
he she they we you i him her them us me his hers their our your my is was were are be been being had has have do did does
not no into out up down over there here just would could""".split())
BODY = (r"\bheart (?:\w+ ){0,2}(?:pound|hammer|race|racing|skip|thud|thump|leap|clench|sank|sink)\w*|\bbreath (?:\w+ ){0,3}(?:hitch|caught|catch|didn't know|hadn't realized|hadn't known)\w*|"
        r"\b(?:let out|releas\w+|exhal\w+) (?:a|the) (?:\w+ ){0,2}breath|\bbreath (?:he|she|they|I)(?: had|'d)? (?:been holding|(?:didn't|hadn't) \w+)|\btook a (?:\w+ )?breath\b|"
        r"\b(?:shiver|chill)s? (?:\w+ ){0,3}(?:spine|back)\b|\blump (?:\w+ ){0,3}throat\b|\bknuckles (?:\w+ ){0,3}white|\bwhite[- ]knuckl|"
        r"\bstomach (?:\w+ ){0,2}(?:drop|churn|lurch|knot|twist|turn)\w*|\b(?:barely|scarcely|just) (?:above )?a whisper\b|\beyes (?:\w+ )?widen\w*|"
        r"\bjaw (?:\w+ )?(?:clench|tighten|set)\w*|\bblood (?:\w+ ){0,2}(?:ran|run|went|turned) (?:cold|to ice)|\bswallow(?:ed|ing) hard\b|\b(?:hands|fingers|lips|voice) (?:\w+ )?trembl\w+|"
        r"\bdidn't (?:quite )?reach (?:his|her|their|my) eyes\b|\btears (?:\w+ )?(?:prick|stung|sting|well)\w*")
NUM = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|thirty|forty)"
UNIT = r"(?: (?:seconds?|minutes?|steps?|beats?))?"
# (name, regex, where to look: n = narration, t = everything, d = dialogue)
PATTERNS = [
    ("staged negation (it wasn't X. it was Y)", r"\b(?:was|were|is|did|had)(?: not|n't|n’t)\b[^.!?\n]{1,70}[.;,—–] ?(?:it|this|that|he|she|they) (?:was|were|is|had|did)\b|\bnot (?:just|only|merely|simply)\b[^.!?\n]{1,70}\bbut\b|\bnot [^.,;!?\n]{1,40}[,;—–] ?but\b", "n"),
    ("negations in a row", r"(?:\b(?:no|not|nothing|never|nobody|no one|neither|nor|\w+n['’]t)\b[^.!?,\n]{0,45}[.!?,] ?){3,}", "n"),
    ("no one / nobody + verb", r"\b(?:no one|nobody) \w+", "n"),
    ("something + vague verb", r"\bsomething (?:had |has |was |in \w+ (?:had |\w+ )?)?(?:shift|chang|flicker|stir|pass|cross|snap|broke|break|loosen|tighten|settl|unspoken|else|like|dark|ancient|deeper|older)\w*|\bcouldn['’]t (?:quite )?(?:name|place|explain|say why)\b|\bfor reasons (?:he|she|they|I) couldn['’]t\b", "n"),
    ("as if / as though", r"\bas (?:if|though)\b", "n"),
    ("simile with like", r"\blike (?:a|an|the|some)\b", "n"),
    ("the kind of X that Y", r"\bthe (?:kind|sort) of \w+(?: \w+)? (?:that|who|you)\b|\bthe way (?:a|an|you|people)\b", "n"),
    ("for a moment / a beat", r"\bfor (?:a|one) (?:\w+ )?(?:moment|second|instant|heartbeat|beat)\b|\ba beat\b|\bin that moment\b", "n"),
    ("chopped counting", rf"\b{NUM}{UNIT}[.,…]+ (?:and )?(?:then )?{NUM}{UNIT}[.,…]", "t"),
    ("echo that inflates (X. Too X)", r"\b(\w{4,})[.,] (?:\w+ )?(?:too|very|far too|so) \1\b", "t"),
    ("stock body emotion", BODY, "n"),
    ("silence that acts", r"\b(?:silence|quiet) (?:\w+ ){0,2}(?:stretch|fell|fall|hung|hang|settl|fill|press|descend|swallow|grew|grow|thicken|linger|follow)\w*|\bhung in the air\b|\bthe air (?:\w+ ){0,3}(?:thick|heavy|charged)\b", "n"),
    ("explains the meaning", r"\b(?:he|she|they|I) (?:\w+ )?(?:realized|understood|knew)(?: then| now)?(?: that)?\b|\ba (?:reminder|testament|symbol|metaphor)\b|\bas if to say\b|\bit was (?:his|her|their) way of\b", "n"),
    ("filter verb (saw, felt, heard, noticed)", r"\b(?:he|she|they|I) (?:could )?(?:see|saw|feel|felt|hear|heard|notice|noticed|watched)\b", "n"),
    ("-ly adverb", r"\b(?!only|early|family|reply|supply|apply|belly|holy|ugly|lonely|silly|July|really|likely|daily|fly|rely|jelly|bully|Emily|Sally|Lily|Molly|Billy|Kelly|Holly|Italy)\w{3,}ly\b", "n"),
    ("trailing -ing phrase", r",(?: \w+){0,3} (?!during|nothing|something|anything|everything|evening|morning|king|ring|string|spring|thing|ceiling|wedding|building)\w{3,}ing\b[^.!?,;\n]{0,70}[.!?]", "n"),
    ("dash in the narration", r"\w ?[—–] ?\w|\w -- ?\w", "n"),
    ("tag other than said/asked", r"\b(?:he|she|they|I|[A-Z][a-z]+) (?:murmured|whispered|breathed|retorted|mused|hissed|growled|muttered|exclaimed|stammered|quipped|intoned|declared|sighed|chuckled)\b", "n"),
    ("therapy or dubbed line", r"\bare you (?:okay|ok|all right|alright)\b|\bI understand (?:how|what|that) you\b|\bthank you for (?:being|telling|sharing|trusting|your)\b|\bI (?:hear|see) you\b|\bthat means (?:a lot|so much|everything)\b|\bI['’]m here for you\b|\bit['’]s going to be (?:okay|ok|all right|alright)\b|\byou['’]re not alone\b|\bwe need to talk\b|\bI feel (?:like you|that you)\b", "d"),
]
MARKS = r"\b(?:like|dude|man|bro|yeah|nah|okay|ok|well|um|uh|you know|I mean|I guess|kinda|gonna|wanna|ain['’]t|y['’]all|sir|ma['’]am|son|love|mate|honey|sweetheart)\b"
CONTRACTION = re.compile(r"\b\w+['’](?:s|t|re|ve|ll|d|m)\b", re.I)
EXPANDABLE = re.compile(r"\b(?:I am|I will|I have|I would|you are|you will|you have|he is|she is|it is|we are|we will|they are|that is|do not|does not|did not|cannot|can not|will not|would not|is not|are not|was not)\b", re.I)


def read(path):
    if path == "-":
        return sys.stdin.read()
    if path.lower().endswith(".docx"):
        w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        return "\n".join("".join(t.text or "" for t in p.iter(w + "t")) for p in root.iter(w + "p"))
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return f.read()


def words(t):
    return WORD.findall(t)


def sentences(t):
    t = ABBREV.sub(lambda m: m.group(1) + "\u0001", t)
    parts = re.split(r"(?<=[.!?…])[\"”’»*_]*\s+(?=[\"“‘«*_(\[]*[A-ZÀ-Ý0-9])", t)
    return [p.replace("\u0001", ".").strip() for p in parts if words(p)]


def clip(t, n=90):
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


VERBS = (r"(?:said|says|asked|asks|answered|replied|told|called|shouted|yelled|whispered|murmured|muttered|insisted|repeated|added|went on|"
         r"snapped|warned|begged|explained|continued|agreed|protested|admitted|confessed|corrected|ordered|cried|hissed|breathed|sighed|lied|offered|tried|finished)")
TITLE = r"(?:(?:Mr|Mrs|Ms|Miss|Dr|Aunt|Uncle|Old|Sister|Father|Officer|Captain)\.? )?"
PRONOUN = {"He", "She", "They", "It", "I", "We", "You", "The", "A", "And", "But", "Then", "His", "Her", "My"}


def speaker(tag):
    for rx in (rf"\b{VERBS} ({TITLE}[A-ZÀ-Ý][\w'’À-ÿ]+)", rf"({TITLE}[A-ZÀ-Ý][\w'’À-ÿ]+) (?:\w+ )?{VERBS}\b", rf"^\W*({TITLE}[A-ZÀ-Ý][\w'À-ÿ]+) \w+"):
        m = re.search(rx, tag)
        if m and m.group(1) not in PRONOUN:
            return m.group(1)
    return None


def quote_style(text):
    double = len(re.findall(r"[\"“]", text))
    single = len(re.findall(r"(?:^|(?<=[\s(—–]))[‘'](?=\w)", text, re.M))
    dashes = len(re.findall(r"^\s*[—–]\s*\w", text, re.M))
    best = max(double / 2, single, dashes)
    if not best:
        return None
    return "double" if best == double / 2 else "single" if best == single else "dash"


QUOTED = {"double": re.compile(r"“([^”\n]*)(?:”|$)|\"([^\"\n]*)(?:\"|$)"),
          "single": re.compile(r"(?:^|(?<=[\s(—–]))[‘']((?:[^’'\n]|[’'](?=\w))*)(?:[’'](?!\w)|$)")}


def split_text(text):
    """Returns narration [(line, text, end of scene, kind)] and dialogue turns."""
    lines = text.replace("\r\n", "\n").split("\n")
    style = quote_style(text)
    label = re.compile(r"^\s*(?:[-*•]\s+)?\**([A-ZÀ-Ý][\wÀ-ÿ.'’ ]{0,28}?)\**\s*(\([^)]{0,120}\))?\s*\**:\**\s*(\S.*)$")
    names = Counter()
    for l in lines:
        m = label.match(l)
        if m and m.group(1).strip().lower() not in LABELS:
            names[m.group(1).strip()] += 1
    speakers = {n for n, c in names.items() if c >= 2}
    narr, turns = [], []
    for i, l in enumerate(lines, 1):
        s = re.sub(r"^>\s?", "", l.strip())
        if not words(s):
            if narr and re.fullmatch(r"[\s*#_—–•✦~-]+", s or "x"):
                narr[-1][2] = True
            continue
        heading = len(words(s)) <= 8 and not re.search(r"[.!?…:,;—–][\"”’'*_)]*$", s) and s[0] not in DASH + "-\"“‘'"
        if s.startswith("#") or s.startswith("|") or heading:
            if narr:
                narr[-1][2] = True
            continue
        m = label.match(s)
        if m and m.group(1).strip() in speakers:
            line = re.sub(r"\[[^\]]*\]", "", m.group(3)).strip(" \"“”*")
            turns.append({"line": i, "who": m.group(1).strip(), "said": line})
            continue
        if style == "dash" and s[0] in DASH:
            seg = re.split(r"\s+[—–]\s*(?=\S)", s.lstrip(DASH + " "))
            aside = " ".join(seg[1::2])
            turns.append({"line": i, "who": speaker(aside), "said": " ".join(seg[0::2]).strip()})
            if words(aside):
                narr.append([i, aside.strip(), False, "tag"])
            continue
        if style in QUOTED:
            said = [next((g for g in m.groups() if g is not None), "") for m in QUOTED[style].finditer(s)]
            said = [x.strip() for x in said if words(x)]
            rest = re.sub(r"\s+", " ", QUOTED[style].sub(" ", s)).strip()
            whole = said and (len(words(" ".join(said))) >= 3 or re.search(r"[.!?,…—–]$", said[0]))      # a quoted word inside the narration is not a line
            if whole:
                turns.append({"line": i, "who": speaker(rest), "said": " ".join(said)})
                if words(rest):
                    narr.append([i, rest, False, "tag"])
                continue
        narr.append([i, s, False, "par"])
    if narr:
        narr[-1][2] = True
    return narr, turns


def runs(values, test, least):
    out, start = [], None
    for i, v in enumerate(values + [None]):
        ok = v is not None and test(i)
        if ok and start is None:
            start = i
        if not ok and start is not None:
            if i - start >= least:
                out.append((start, i))
            start = None
    return out


def measure(text):
    narr, turns = split_text(text)
    sen = [(l, f) for l, t, _, kind in narr for f in sentences(t) if kind == "par"]
    size = [len(words(f)) for _, f in sen]
    nw = sum(len(words(t)) for _, t, _, _ in narr)
    dw = sum(len(words(t["said"])) for t in turns)
    total = nw + dw
    r = {"words": total, "narration_words": nw, "dialogue_words": dw, "narration_sentences": len(sen)}
    if size:
        mean = st.mean(size)
        r["rhythm"] = {
            "mean": round(mean, 1), "median": st.median(size),
            "variation": round(st.pstdev(size) / mean, 2) if mean else 0,
            "up_to_4_words_%": round(100 * sum(x <= 4 for x in size) / len(size)),
            "over_25_%": round(100 * sum(x > 25 for x in size) / len(size)),
            "short_bursts": [{"line": sen[a][0], "text": clip(" ".join(f for _, f in sen[a:b]))}
                             for a, b in runs(size, lambda i: size[i] <= 4, 3)],
            "same_length": same_length(size, sen),
        }
    pars = [(l, t, end) for l, t, end, kind in narr if kind == "par"]
    op = Counter(words(t)[0].lower() for _, t, _ in pars)
    os_ = Counter(words(f)[0].lower() for _, f in sen)
    r["paragraph_openings"] = [(w, c) for w, c in op.most_common(6) if c >= 3]
    r["sentence_openings"] = [(w, c) for w, c in os_.most_common(6) if c >= 4]
    closes = []
    for l, t, end in pars:
        fs = sentences(t)
        if len(fs) > 1 or end:
            f = fs[-1] if fs else ""
            if 0 < len(words(f)) <= 6:
                closes.append({"line": l, "end_of_scene": bool(end), "sentence": clip(f)})
    r["paragraphs"] = len(pars)
    r["short_closes"] = closes
    r["repetitions"] = repetitions([t for _, t, _, _ in narr] + [t["said"] for t in turns])
    r["constructions"] = constructions(narr, turns, total)
    r["dialogue"] = dialogue(turns)
    return r


def same_length(size, sen):
    out, a = [], 0
    while a < len(size):
        b, mn, mx = a, size[a], size[a]
        while b + 1 < len(size) and max(mx, size[b + 1]) - min(mn, size[b + 1]) <= 2:
            b += 1
            mn, mx = min(mn, size[b]), max(mx, size[b])
        if b - a >= 3 and mx > 4:
            out.append({"line": sen[a][0], "sentences": b - a + 1, "words": f"{mn} to {mx}", "text": clip(sen[a][1])})
        a = b + 1
    return out


def repetitions(blocks):
    c = Counter()
    for t in blocks:
        for f in sentences(t):
            p = [x.lower() for x in words(f)]
            for n in (3, 4, 5, 6):
                for i in range(len(p) - n + 1):
                    g = p[i:i + n]
                    if sum(x not in EMPTY for x in g) >= 2:
                        c[" ".join(g)] += 1
    good = [(g, k) for g, k in c.items() if k >= 3]
    good.sort(key=lambda x: (-len(x[0].split()), -x[1]))
    keep = []
    for g, k in good:
        if not any(f" {g} " in f" {h} " and k <= kk for h, kk in keep):
            keep.append((g, k))
    return sorted(keep, key=lambda x: -x[1])[:15]


def constructions(narr, turns, total):
    out = []
    for name, rx, where in PATTERNS:
        rx = re.compile(rx) if name.startswith("tag other") else re.compile(rx, re.I)
        found = []
        if where in "nt":
            found += [(l, m.group(0)) for l, t, _, _ in narr for m in rx.finditer(t)]
        if where in "dt":
            found += [(t["line"], m.group(0)) for t in turns for m in rx.finditer(t["said"])]
        if found:
            found.sort()
            out.append({"name": name, "times": len(found), "per_thousand": round(1000 * len(found) / max(total, 1), 1),
                        "examples": [f"{l}: {clip(x, 70)}" for l, x in found[:5]]})
    return sorted(out, key=lambda x: -x["times"])


CUT = re.compile(r"(?:…|\.\.\.|[—–]|--)[\"”’']?$")


def dialogue(turns):
    if not turns:
        return None
    size = [len(words(t["said"])) for t in turns]
    by = defaultdict(list)
    for t in turns:
        if t["who"]:
            by[t["who"]].append(t["said"])
    people = []
    for q, fs in sorted(by.items(), key=lambda x: -len(x[1])):
        ts = [len(words(f)) for f in fs]
        marks = Counter(m.group(0).lower() for f in fs for m in re.finditer(MARKS, f, re.I))
        people.append({"name": q, "lines": len(fs), "mean_words": round(st.mean(ts), 1),
                       "questions_%": round(100 * sum("?" in f for f in fs) / len(fs)),
                       "cut_off_%": round(100 * sum(bool(CUT.search(f)) for f in fs) / len(fs)),
                       "marks": [f"{m} {c}" for m, c in marks.most_common(4)]})
    con = sum(len(CONTRACTION.findall(t["said"])) for t in turns)
    exp = sum(len(EXPANDABLE.findall(t["said"])) for t in turns)
    return {"turns": len(turns), "mean_words": round(st.mean(size), 1),
            "variation": round(st.pstdev(size) / st.mean(size), 2) if st.mean(size) else 0,
            "no_owner_found": sum(t["who"] is None for t in turns),
            "contracted_%": round(100 * con / (con + exp)) if con + exp else None,
            "cut_off_%": round(100 * sum(bool(CUT.search(t["said"])) for t in turns) / len(turns)),
            "people": people}


def show(r, name):
    print(f"== {name}")
    print(f"{r['words']} words ({r['narration_words']} of narration, {r['dialogue_words']} of dialogue)")
    if r["words"] < 300:
        print("Short text: percentages and variation swing a lot. Use only the list of passages.")
    q = r.get("rhythm")
    if q:
        print(f"\nRHYTHM OF THE NARRATION ({r['narration_sentences']} sentences)")
        print(f"  mean {q['mean']} words, median {q['median']}, variation {q['variation']}; "
              f"up to 4 words {q['up_to_4_words_%']}%, over 25 {q['over_25_%']}%")
        for x in q["short_bursts"][:8]:
            print(f"  burst of short sentences, line {x['line']}: {x['text']}")
        for x in q["same_length"][:8]:
            print(f"  {x['sentences']} sentences in a row of {x['words']} words, line {x['line']}: {x['text']}")
    print("\nOPENINGS AND CLOSES")
    print("  paragraphs that open alike:", ", ".join(f"{w} ({c})" for w, c in r["paragraph_openings"]) or "nothing that stands out")
    print("  sentences that open alike:", ", ".join(f"{w} ({c})" for w, c in r["sentence_openings"]) or "nothing that stands out")
    fs = r["short_closes"]
    print(f"  closes of up to 6 words: {len(fs)} in {r['paragraphs']} paragraphs of narration")
    for x in fs[:12]:
        print(f"    line {x['line']}{' (end of scene)' if x['end_of_scene'] else ''}: {x['sentence']}")
    if r["repetitions"]:
        print("\nREPEATED PHRASES (3 times or more)")
        for g, k in r["repetitions"]:
            print(f"  {k}x {g}")
    if r["constructions"]:
        print("\nCONSTRUCTIONS TO LOOK AT")
        for x in r["constructions"]:
            print(f"  {x['times']}x {x['name']} ({x['per_thousand']} per thousand)")
            for e in x["examples"]:
                print(f"      line {e}")
    d = r["dialogue"]
    if d:
        c = "" if d["contracted_%"] is None else f", contracted {d['contracted_%']}% of the time it could be"
        print(f"\nDIALOGUE\n  {d['turns']} lines, mean {d['mean_words']} words, variation {d['variation']}, "
              f"cut off {d['cut_off_%']}%{c}, no owner found {d['no_owner_found']}")
        for p in d["people"]:
            print(f"  {p['name']}: {p['lines']} lines, mean {p['mean_words']}, questions {p['questions_%']}%, "
                  f"cut off {p['cut_off_%']}%, marks: {', '.join(p['marks']) or 'none'}")
    print("\nThis shows where to look. It doesn't prove the text is AI, or that it is bad.")


def compare(a, b):
    print("== BEFORE -> AFTER")

    def row(n, x, y):
        print(f"  {n}: {x} -> {y}")
    row("words", a["words"], b["words"])
    ra, rb = a.get("rhythm"), b.get("rhythm")
    if ra and rb:
        for k, n in (("mean", "mean sentence length"), ("variation", "variation in length"), ("up_to_4_words_%", "sentences up to 4 words %")):
            row(n, ra[k], rb[k])
        row("bursts of short sentences", len(ra["short_bursts"]), len(rb["short_bursts"]))
    row("short closes", len(a["short_closes"]), len(b["short_closes"]))
    ca = {x["name"]: x["times"] for x in a["constructions"]}
    cb = {x["name"]: x["times"] for x in b["constructions"]}
    for n in sorted(set(ca) | set(cb), key=lambda n: -(ca.get(n, 0))):
        if ca.get(n, 0) != cb.get(n, 0):
            row(n, ca.get(n, 0), cb.get(n, 0))
    for n in cb:
        if cb[n] > ca.get(n, 0):
            print(f"  CAREFUL: the revision raised '{n}'. See whether it became a new habit.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--compare", metavar="BEFORE", help="an earlier version (or another text by the same author) to compare with")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    for s in (sys.stdout, sys.stdin):
        try:
            s.reconfigure(encoding="utf-8")
        except AttributeError:
            pass
    try:
        r = measure(read(a.file))
        before = measure(read(a.compare)) if a.compare else None
    except (OSError, zipfile.BadZipFile, KeyError) as e:
        sys.exit(f"Couldn't read the file: {e}")
    if not r["words"]:
        sys.exit("The file has no text.")
    if a.json:
        print(json.dumps({"after": r, "before": before} if before else r, ensure_ascii=False, indent=1))
        return
    show(r, a.file)
    if before:
        print()
        compare(before, r)


if __name__ == "__main__":
    main()
