---
name: natural-writing
description: Write or rewrite blog posts, articles, LinkedIn/Facebook posts, newsletters, essays, About pages, product copy, cover letters and other prose so it reads like a specific human wrote it, not like generic AI output. Avoids the known "signs of AI writing" (puffery like "stands as a testament", AI vocabulary like delve/tapestry/pivotal, "not just X but Y", rule-of-three lists, -ing tails, vague "experts say", Challenges/Future Outlook endings, emoji headings, em-dash habits, chatbot leftovers) and ships a checker script. Use this whenever the user asks you to write, draft, edit, polish or "humanize" any blog article, post, caption, story, essay or long-form text, or says it "sounds like AI", "too robotic", "make it natural", "write in my voice", even if they don't mention AI at all.
---

# Natural writing

Help the user write prose that sounds like a real person with real knowledge wrote it.

The goal is **better writing**, not hiding from detectors. AI text is recognisable mostly because it is generic: it swaps specific, odd, true details for safe, positive, important-sounding filler. If you fix that, most of the "tells" disappear on their own. Removing banned words from a generic draft only produces a generic draft with different words, so work in this order: **substance first, voice second, tells last.**

`references/ai-patterns.md` lists all the patterns (from Wikipedia's "Signs of AI writing" page, adapted for blogs). Read it before your first draft in a session, and again when a revision still feels "off".

## 1. Get the raw material before writing

Generic text comes from having nothing specific to say. Before drafting, collect from the user (ask only for what's missing; if they gave you notes, mine them first):

- **Who it's for** and what the reader should do or feel afterwards.
- **Their real experience**: what happened, numbers, names, dates, places, tools, mistakes, what surprised them.
- **Their opinion**: what they think others get wrong. A post with no claim anyone could disagree with reads like AI.
- **Their voice**: a past post, message or paragraph they wrote. Copy its sentence length, slang, humour, punctuation and language mix (e.g. Banglish). If English isn't their first language, keep their natural phrasing; don't "upgrade" it into polished corporate English.

If the user just says "write a blog about X" and gives nothing, write it, but mark places with `[your example: ...]` where a real detail would make it better, and tell them so. Never invent fake personal anecdotes, quotes, statistics or sources and present them as real.

## 2. Draft like a person

- **Specific over impressive.** "We cut the page load from 4.1s to 1.3s by removing two analytics scripts" beats "significantly enhanced performance". Concrete comparisons beat superlatives ("about the size of a cricket ball", not "remarkably small").
- **Plain verbs.** Use *is, has, used, made, tried, said*. Avoid *serves as, stands as, boasts, showcases, leverages, utilizes, features*.
- **Say the relationship.** Not "X is associated with Y", but "X caused / funded / replaced Y".
- **Name your sources** or say it's your own view. No "experts agree", "studies show", "many believe".
- **Commit.** Use definite statements, "the only", "the first", "I was wrong". Hedge only where you genuinely aren't sure, and say why.
- **Uneven rhythm.** Mix short and long sentences. A fragment now and then. Don't make every paragraph the same size or every list three items.
- **Start in the middle.** Open with the thing that happened, the number, or the claim. Skip "In today's fast-paced world" and any definition of the topic.
- **End when you're done.** No "In conclusion", no recap of what you just said, no "Challenges and Future Outlook" section, no inspirational last line about the journey ahead. End on a concrete next step, an open question you actually have, or just the last point.
- **Formatting a human would use.** For a blog: sentence-case headings, bold rarely, lists only for genuinely list-like content, no emoji at the start of headings or bullets, no "**Label:** text" bullet walls. Match the platform: a Facebook post has no headings at all.
- **Punctuation.** A few em dashes are fine; one every other sentence is a tell. Don't overcorrect by chopping everything into short full stops either. Use commas, parentheses and colons the way the user does.

## 3. Check the draft

Save the draft to a file and run:

```bash
python3 <skill-dir>/scripts/ai_tell_check.py draft.md
```

It flags AI vocabulary, puffery, negative parallelisms, -ing tails, vague attribution, stock openers/closers, chatbot leftovers, placeholders, heading/emoji/bold habits, em-dash density and flat sentence rhythm, with line numbers. It is a **pointer, not a judge**: one hit can be fine ("a robust bridge" in an engineering post), and a clean score doesn't make a generic text good. Fix each hit by **rewriting the sentence with a real detail**, not by swapping in a synonym (swapping "pivotal" for "critical" fixes nothing).

Then reread once as the reader: Would they learn something they couldn't get from any other post on this topic? Does any sentence say nothing? Delete it.

## 4. Hand back

Give the final text, then (briefly) the 2–4 biggest changes you made and any `[your example: ...]` slots the user should fill. If you rewrote the user's own draft, keep their meaning, facts and voice; change only what's generic or wrong.

## Notes

- This applies to any language, but the word lists and checker are English. For Bangla or Banglish, apply sections 1–2 by judgement.
- Don't add "this was written by a human" claims or anything meant to deceive a reader about authorship. The skill makes writing specific and personal; it doesn't fake provenance.
