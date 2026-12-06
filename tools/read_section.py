#!/usr/bin/env python3
"""Print only the named sections of a Markdown rulebook, so an agent never reads the whole file.

    read_section.py --list RULES.md                   # show the headings
    read_section.py RULES.md "Order states" "Refunds"  # print just those sections

Matching: case-insensitive part of the heading text, ignoring #, backticks and bold/italic
marks. A matched heading brings its sub-headings with it.

A name that matches nothing, or more than one heading, is an ERROR, not an empty result.
Otherwise a renamed heading would quietly return nothing, and the agent would stop reading
a rule it depends on: a failure that looks exactly like success.

Exit 0 every name found · 1 a name not found or ambiguous (the heading map is printed) ·
2 the file could not be read.
"""
import re, sys

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def clean(text):
    return re.sub(r"[`*_]", "", text).strip().lower()


def headings(lines):
    """[(line index, level, text)], skipping fenced code blocks."""
    out, fenced = [], False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        m = HEADING.match(line)
        if m and not fenced:
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def print_map(heads):
    for _, level, text in heads:
        print("  " * (level - 1) + text)


def main(argv):
    if len(argv) == 2 and argv[0] == "--list":
        path, names = argv[1], None
    elif len(argv) >= 2:
        path, names = argv[0], argv[1:]
    else:
        print(__doc__)
        return 2
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError as e:
        print(f"ERROR cannot read {path}: {e}\nfix: check the path")
        return 2

    heads = headings(lines)
    if names is None:
        print_map(heads)
        return 0

    chunks, bad = [], []
    for name in names:
        hits = [h for h in heads if clean(name) in clean(h[2])]
        if len(hits) != 1:
            found = "nothing" if not hits else ", ".join(repr(h[2]) for h in hits)
            bad.append(f"{name!r} matched {found}")
            continue
        start, level, _ = hits[0]
        end = next((i for i, lv, _ in heads if i > start and lv <= level), len(lines))
        chunks.append("\n".join(lines[start:end]).rstrip())

    if bad:
        for b in bad:
            print(f"ERROR {b}")
        print("fix: use a name that matches exactly one heading. Headings in", path + ":")
        print_map(heads)
        return 1
    print("\n\n".join(chunks))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
