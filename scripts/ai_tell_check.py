#!/usr/bin/env python3
"""Flag common "signs of AI writing" in an English text or Markdown draft.

Usage:
  python3 ai_tell_check.py draft.md
  cat draft.md | python3 ai_tell_check.py -
  python3 ai_tell_check.py draft.md --json

This is a pointer, not a detector. A hit means "look at this sentence",
not "this was written by AI". Fix hits by rewriting with a concrete detail,
not by swapping in a synonym.
"""
import json
import re
import statistics
import sys
from typing import Any

W = r"\b"

AI_VOCAB = [
    r"delv(e|es|ed|ing)", r"tapestr(y|ies)", r"testament", r"pivotal", r"crucial(ly)?",
    r"intricat(e|ely|acies)", r"vibrant", r"boast(s|ed|ing)?", r"showcas(e|es|ed|ing)",
    r"underscor(e|es|ed|ing)", r"foster(s|ed|ing)?", r"enhanc(e|es|ed|ing|ement)",
    r"robust", r"landscape", r"meticulous(ly)?", r"garner(s|ed|ing)?", r"bolster(s|ed|ing)?",
    r"interplay", r"enduring", r"seamless(ly)?", r"elevat(e|es|ed|ing)", r"unlock(s|ed|ing)?",
    r"unleash(es|ed|ing)?", r"realm", r"embark(s|ed|ing)?", r"game[- ]changer",
    r"leverag(e|es|ed|ing)", r"holistic", r"nuanced", r"multifaceted", r"ever[- ]evolving",
    r"ever[- ]changing", r"paramount", r"myriad", r"plethora", r"deep dive", r"synerg(y|ies)",
    r"align(s|ed)? with", r"resonat(e|es|ed|ing) with", r"valuable insights?",
    r"navigat(e|es|ing) the", r"cutting[- ]edge", r"transformative", r"empower(s|ed|ing)?",
]

PUFFERY = [
    r"stands? as", r"serves? as", r"(is|was|stands as) a testament", r"a (testament|reminder) to",
    r"plays? an? (crucial|pivotal|vital|key|significant|important) role",
    r"(crucial|pivotal|vital|key|significant) (role|moment|milestone)", r"indelible mark",
    r"deeply rooted", r"setting the stage", r"rich (history|heritage|tradition|culture)",
    r"nestled", r"in the heart of", r"renowned", r"groundbreaking", r"commitment to",
    r"diverse array", r"natural beauty", r"has (shaped|sparked) (conversations?|discussions?|debates?)",
    r"(social media|online|digital) presence", r"(featured|profiled|cited) in",
    r"(local|regional|national|international) media outlets",
]

VAGUE = [
    r"experts? (say|says|argue|agree|believe|note)", r"studies (show|suggest)",
    r"research (shows|suggests)", r"some (critics|experts|people) (argue|say|believe)",
    r"many (believe|argue|say)", r"observers (note|have)", r"industry reports",
    r"associated with", r"in connection (with|to)", r"it is (widely|generally) (believed|accepted)",
]

STOCK = [
    r"in today'?s (fast[- ]paced|digital|modern|ever[- ]changing) (world|age|era|landscape)",
    r"in (conclusion|summary)", r"to sum (it )?up", r"^overall,", r"^ultimately,",
    r"at the end of the day", r"let'?s dive( in)?", r"without further ado",
    r"whether you'?re an? .{1,40} or", r"look no further", r"it'?s (important|worth|crucial) to (note|remember|mention)",
    r"it is (important|worth|crucial) (to note|noting|to remember)", r"the world of",
    r"(challenges|future) (and|&) (legacy|outlook|opportunities)", r"future outlook",
    r"despite (its|these|their) (challenges|success)", r"a journey", r"stay tuned",
    r"^(additionally|moreover|furthermore|notably),",
]

CHATBOT = [
    r"certainly!", r"of course!", r"great question", r"i hope this helps", r"let me know if",
    r"would you like (me )?to", r"here is (a|an|the) ", r"you'?re absolutely right",
    r"as an ai( language model)?", r"as of my (last|latest) (knowledge|training) (update|cutoff)",
    r"based on (the )?available information", r"while specific details are (limited|scarce)",
    r"not (widely|extensively) documented", r"should be (treated|presented|viewed) as .{1,60} rather than",
    r"does not (by itself )?establish", r"i have carefully reviewed", r"apologi[sz]e for any inconvenience",
    r"keeps? (his|her|their) personal (life|details) private", r"maintains? a low profile",
]

ING_TAIL = r",\s+(highlighting|underscoring|emphasi[sz]ing|showcasing|reflecting|ensuring|contributing to|fostering|cultivating|solidifying|cementing|demonstrating|signal(l)?ing|marking|paving the way|making it)\b"

NEG_PARALLEL = [
    r"\bnot (just|only|merely|simply) [^.?!\n]{1,80}?\bbut( also)?\b",
    r"\bit'?s not (just |only )?[^.?!\n]{1,50}?[,;:—-]+\s*it'?s\b",
    r"\bisn'?t (just|only|merely) (about )?",
    r"\bno [^.?!\n]{1,30}, no [^.?!\n]{1,30}, just\b",
    r"\brather than\b",
]

PLACEHOLDER = [
    r"\[(your|insert|add|company|name|year|date|link|url|article)[^\]]{0,40}\]",
    r"\b(19|20)\d\d-xx-xx\b", r"insert_[a-z_]+", r"example\.com", r"utm_source=",
    r"referrer=grok", r"oaicite", r"contentreference", "↩",
]

SMALL = {"a", "an", "the", "and", "but", "or", "for", "nor", "on", "at", "to", "of", "in", "by", "with", "vs", "is"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅]")


def find_all(patterns, lines, flags=re.I):
    hits = []
    for pat in patterns:
        rx = re.compile(pat if pat.startswith("^") else W + pat if pat[0].isalnum() else pat, flags | re.M)
        for n, line in enumerate(lines, 1):
            for m in rx.finditer(line):
                hits.append((n, m.group(0)))
    return sorted(hits)


def sentences(text):
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith(("#", "-", "*", "|", ">")))
    parts = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", body))
    return [p for p in parts if len(p.split()) >= 3]


def is_title_case(h):
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'-]*", h)]
    content = [w for i, w in enumerate(words) if i > 0 and w.lower() not in SMALL]
    return len(content) >= 2 and all(w[0].isupper() for w in content)


def analyse(text):
    lines = text.splitlines()
    words = len(re.findall(r"\b\w+\b", text)) or 1
    r: dict[str, Any] = {"words": words, "categories": {}}

    def add(name, hits, note):
        r["categories"][name] = {"note": note, "hits": hits}

    add("AI vocabulary", find_all(AI_VOCAB, lines), "Words models overuse. Many together = strong tell.")
    add("Puffery / inflated significance", find_all(PUFFERY, lines), "Replace with what actually happened.")
    add("Vague attribution / connection", find_all(VAGUE, lines), "Name the source or the real relationship.")
    add("Stock openers, closers, transitions", find_all(STOCK, lines), "Start in the middle; end when done.")
    add("Chatbot leftovers / disclaimers", find_all(CHATBOT, lines), "Delete; these never belong in a post.")
    add("-ing tail phrases", find_all([ING_TAIL], lines), "End the sentence; give the effect its own evidence.")
    add("Negative parallelism", find_all(NEG_PARALLEL, lines), "'Not X but Y' / 'Y rather than X'. Fine once; a habit is a tell.")
    add("Placeholders / chatbot artifacts", find_all(PLACEHOLDER, lines), "Fill in or remove before publishing.")

    fmt = []
    for n, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith("#"):
            h = s.lstrip("#").strip()
            if is_title_case(h):
                fmt.append((n, "Title Case heading: " + h[:60]))
            if EMOJI.match(h):
                fmt.append((n, "emoji at start of heading"))
        if re.match(r"^\s*([-*]|\d+\.)\s+", line):
            item = re.sub(r"^\s*([-*]|\d+\.)\s+", "", line)
            if EMOJI.match(item):
                fmt.append((n, "emoji at start of list item"))
            if re.match(r"\*\*[^*]{1,40}\*\*\s*[:—-]", item):
                fmt.append((n, "bold-label bullet"))
    add("Formatting habits", fmt, "Sentence-case headings, no emoji bullets, few bold-label lists.")

    em = text.count("—") + len(re.findall(r"\s--\s", text))
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", text))
    curly = len(re.findall("[“”‘’]", text))
    sents = sentences(text)
    lens = [len(s.split()) for s in sents]
    r["stats"] = {
        "em_dashes": em, "em_dashes_per_1000_words": round(em * 1000 / words, 1),
        "bold_spans": bold, "curly_quotes": curly, "sentences": len(sents),
        "avg_sentence_words": round(statistics.mean(lens), 1) if lens else 0,
        "sentence_length_stdev": round(statistics.pstdev(lens), 1) if len(lens) > 1 else 0,
    }
    warn = []
    if words >= 150 and em * 1000 / words > 8:
        warn.append("Heavy em-dash use. Keep a few; use commas, colons or parentheses for the rest.")
    if words >= 150 and bold * 1000 / words > 10:
        warn.append("Lots of bold. Keep it for the one or two things a skimmer must see.")
    if len(lens) >= 8 and statistics.pstdev(lens) < 0.35 * statistics.mean(lens):
        warn.append("Sentence lengths are very even. Mix short punches with longer sentences.")
    triads = len(re.findall(r"\b[\w'-]+, [\w'-]+,? (and|or) [\w'-]+\b", text))
    r["stats"]["three_item_lists"] = triads
    if words >= 150 and triads * 1000 / words > 6:
        warn.append("Many 'X, Y, and Z' triplets (rule of three). Vary list lengths.")
    r["warnings"] = warn
    total = sum(len(c["hits"]) for c in r["categories"].values())
    r["total_hits"] = total
    r["hits_per_1000_words"] = round(total * 1000 / words, 1)
    return r


def report(r):
    print(f"Words: {r['words']}   Flags: {r['total_hits']}   ({r['hits_per_1000_words']} per 1000 words)")
    for name, c in r["categories"].items():
        if not c["hits"]:
            continue
        print(f"\n## {name} ({len(c['hits'])}) - {c['note']}")
        for n, t in c["hits"][:40]:
            print(f"  line {n}: {t}")
    s = r["stats"]
    print(f"\n## Stats\n  em dashes: {s['em_dashes']} ({s['em_dashes_per_1000_words']}/1000 words)"
          f"   bold spans: {s['bold_spans']}   curly quotes: {s['curly_quotes']}"
          f"\n  sentences: {s['sentences']}   avg length: {s['avg_sentence_words']} words"
          f"   stdev: {s['sentence_length_stdev']}   'X, Y and Z' lists: {s['three_item_lists']}")
    for w in r["warnings"]:
        print(f"  ! {w}")
    print("\nRough guide: 0-5 flags/1000 words is normal for human prose; 15+ usually reads generic."
          "\nA hit is a pointer, not proof. Rewrite with a concrete detail, don't swap synonyms.")


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 1:
        sys.exit(__doc__)
    text = sys.stdin.read() if args[0] == "-" else open(args[0], encoding="utf-8").read()
    r = analyse(text)
    if "--json" in sys.argv:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        report(r)


if __name__ == "__main__":
    main()
