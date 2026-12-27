# Counts that help

For a longer text, run `scripts/measure_fiction.py`, in this skill's folder. It only reads, and needs nothing but Python 3:

```
python scripts/measure_fiction.py scene.md
python scripts/measure_fiction.py after.md --compare before.md
```

If you can't run it, count for yourself, with code if possible: the length of each sentence and how much it varies; runs of three or more sentences of up to four words; the first word of each paragraph; the last sentence of each paragraph; phrases that appear three times; and, per character, average words per line, questions and cut-off lines.

A number is a place to look, never a target. Compare with another passage by the same author, not with a rule. If two people have the same average, questions and cut-offs, reread their lines. When the speaker's name isn't written next to the line, the script can't find the owner: count those by hand. Counts don't see subtext, jokes or mood. The script knows English only.
