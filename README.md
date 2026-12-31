# natural-writing: Claude skill

A Claude Code skill for writing blog posts, articles and social posts that read like a specific person wrote them, not like generic AI output.

It works in three steps:
1. **Substance first.** Collect real details, numbers, opinions and the writer's own voice before drafting.
2. **Draft like a person.** Plain verbs, specific claims, uneven rhythm, no stock openers or "In conclusion" endings.
3. **Check.** `scripts/ai_tell_check.py` flags the known "signs of AI writing" with line numbers, so you can rewrite those sentences.

The pattern catalog is adapted from Wikipedia's advice page [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup), summarised and reframed for blog writing.

## Files
| File | Purpose |
|---|---|
| `SKILL.md` | Workflow and writing rules |
| `references/ai-patterns.md` | The full pattern catalog: content, language, style, chatbot leftovers, sources, historical signs, signs of human writing, weak signs |
| `scripts/ai_tell_check.py` | Checker for English text or Markdown (Python 3, no dependencies) |

## Install
```bash
git clone <this repo> ~/.claude/skills/natural-writing
```

## Use the checker on its own
```bash
python3 scripts/ai_tell_check.py draft.md
cat draft.md | python3 scripts/ai_tell_check.py -
python3 scripts/ai_tell_check.py draft.md --json
```

The checker reports:
- AI vocabulary and puffery
- vague attribution
- stock openers and closers
- chatbot leftovers
- -ing tails
- "not X but Y" constructions
- placeholders
- heading, emoji and bold habits
- em-dash density
- even sentence lengths and "X, Y and Z" triplets

## Limits
- The checker points at sentences to look at. It is not an AI detector, and a clean score doesn't make a text good. Fix each flag with a concrete detail, not a synonym.
- Word lists are English only.
- The aim is clearer, more specific writing. Don't use it to misrepresent who wrote something.
