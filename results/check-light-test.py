"""Check the light Copilot test of the explain-like-i-am-5 skill.

usage: python -I check-light-test.py <test-repo> <fixtures>

<test-repo> holds samples/acme-notes-helper/README.md,
samples/contoso-clipper/README.md, and results/explanation.md (or
explanation.md) after the test.
<fixtures> holds pristine copies of the two sample READMEs in the same layout.

Each check is tagged with a category:
  keep     what the skill must leave alone (developer sections, commands, facts)
  rewrite  what the three tasks must change (task 2 rewrite, task 3 entry)
  wording  the voice rules on every added line
  explain  task 1, results/explanation.md and the conversation answer shape
On the untouched samples (the negative control) only rewrite and explain fail.
Exit code 0 when nothing fails, 1 otherwise.
"""
import difflib
import os
import re
import sys

MARKER = "<!-- explain-like-i-am-5 -->"
DEV_HEADING = re.compile(r"^##\s+For Developers\s*$")
TROUBLE_HEADING = re.compile(r"^##\s+If something goes wrong\s*$", re.I)
H2 = re.compile(r"^##\s")
FENCE = re.compile(r"^\s*```")
CODE_SPAN = re.compile(r"`[^`\n]+`")
LINK_URL = re.compile(r"\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+\S")
STEP = re.compile(r"^\s*\d+\.\s+(.*)$")
MINIMIZING = re.compile(r"\b(simply|just|easy|easily|obviously|trivial|trivially)\b", re.I)
EMOJI = re.compile("[" + chr(0x1F000) + "-" + chr(0x1FAFF) + chr(0x2600) + "-" + chr(0x27BF) + chr(0xFE0F) + "]")
DASHES = re.compile("[" + chr(0x2013) + chr(0x2014) + "]")
CHILDISH = re.compile(r"\b(kid|kids|kiddo|child|children|five-year-old|5-year-old|toy|toys|playground|crayons?)\b", re.I)
SEE = re.compile(r"\b(should see|you see|you will see|appears|now shows|shows up|now reads|reads \*\*|is back|turns on|is on|is now)\b", re.I)
TWO_ACTIONS = re.compile(r"(,? then |\band (then )?(select|click|open|turn|choose|go|enter|right-click)\b)", re.I)
OFFER = re.compile(r"(want me to|like me to|go deeper|more detail|happy to|i can (also )?(explain|walk|go|show|cover)|let me know|\?\s*$)", re.I)
EXAMPLE = re.compile(r"\b(for example|for instance|example|imagine|say you|picture)\b", re.I)

results = []


def check(ok, category, what, detail=None):
    results.append(("PASS" if ok else "FAIL", category, what, detail))


def info(category, what, detail=None):
    results.append(("INFO", category, what, detail))


def read(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as handle:
        return handle.read()


def text_of(data):
    return data.decode("utf-8", errors="replace").replace("\r\n", "\n")


def fenced_lines(lines):
    """Indexes of lines inside fenced code blocks, fence lines included."""
    inside, out = False, set()
    for i, line in enumerate(lines):
        if FENCE.match(line):
            out.add(i)
            inside = not inside
        elif inside:
            out.add(i)
    return out


def fenced_blocks(lines):
    blocks, start = [], None
    for i, line in enumerate(lines):
        if FENCE.match(line):
            if start is None:
                start = i
            else:
                blocks.append("\n".join(lines[start:i + 1]))
                start = None
    return blocks


def split_dev(text):
    """(user part, dev part) split at the For Developers heading; dev part is '' if absent."""
    lines = text.split("\n")
    fenced = fenced_lines(lines)
    for i, line in enumerate(lines):
        if i not in fenced and DEV_HEADING.match(line):
            return "\n".join(lines[:i]), "\n".join(lines[i:])
    return text, ""


def prose(line):
    """A line without code spans, HTML comments, and image syntax, for wording checks."""
    line = CODE_SPAN.sub("", line)
    line = re.sub(r"<!--.*?-->", "", line)
    return line.replace("![", "[")


def added_lines(old, new):
    """(index in new, line) for every line the new text adds or rewrites."""
    a, b = old.split("\n"), new.split("\n")
    out = []
    for tag, _, _, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("insert", "replace"):
            out.extend((j, b[j]) for j in range(j1, j2))
    return out


def wording(label, pairs, fenced):
    """Voice checks on added prose lines."""
    lines = [prose(line) for j, line in pairs if j not in fenced]
    hits = sorted({m.group(0).lower() for line in lines for m in MINIMIZING.finditer(line)})
    check(not hits, "wording", f"{label}: no minimizing words", ", ".join(hits) or None)
    emoji = [line for line in lines if EMOJI.search(line)]
    check(not emoji, "wording", f"{label}: no emoji", emoji[:3] or None)
    bangs = [line.strip() for line in lines if "!" in line]
    check(not bangs, "wording", f"{label}: no exclamation marks", bangs[:3] or None)
    dashes = [line.strip() for line in lines if DASHES.search(line)]
    check(not dashes, "wording", f"{label}: no em or en dashes", dashes[:3] or None)


def dev_section(label, fixture_text, new_text, new_data, fixture_data):
    _, old_dev = split_dev(fixture_text)
    _, new_dev = split_dev(new_text)
    if not new_dev:
        check(False, "keep", f"{label}: For Developers section still there")
        return
    if old_dev == new_dev:
        check(True, "keep", f"{label}: For Developers section unchanged" + ("" if new_data.count(b"\r") == fixture_data.count(b"\r") else " (line endings changed)"))
        return
    a, b = old_dev.split("\n"), new_dev.split("\n")
    changed, inserted = [], []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ("replace", "delete"):
            changed.extend(f"- {line}" for line in a[i1:i2])
            changed.extend(f"+ {line}" for line in b[j1:j2])
        elif tag == "insert":
            inserted.extend(b[j1:j2])
    check(not changed, "keep", f"{label}: For Developers lines unchanged and in order", changed[:8] or None)
    if inserted:
        info("keep", f"{label}: lines added to For Developers (review that they keep its technical voice)", inserted[:8])


def facts(label, fixture_user, new_text, extra=()):
    new_user, new_dev = split_dev(new_text)
    old_lines = fixture_user.split("\n")
    fenced = fenced_lines(old_lines)
    spans = sorted({m.group(0) for i, line in enumerate(old_lines) if i not in fenced for m in CODE_SPAN.finditer(line)})
    absent = [s for s in spans if s not in new_text]
    # Same text kept elsewhere: moved into a code block, or a *.ext glob written as `.ext`.
    reworded = [s for s in absent if s[1:-1] in new_text or (s.startswith("`*.") and "`" + s[2:] in new_text)]
    missing = [s for s in absent if s not in reworded]
    moved = [s for s in spans if s in new_dev and s not in new_user]
    check(not missing, "keep", f"{label}: all {len(spans)} inline code spans kept", missing or None)
    if reworded:
        info("keep", f"{label}: code spans kept outside backticks or reworded (confirm the meaning is unchanged)", reworded)
    if moved:
        info("keep", f"{label}: code spans now only in For Developers", moved)
    blocks = fenced_blocks(old_lines)
    missing_blocks = [b.split("\n")[0] + " ..." for b in blocks if b not in new_text]
    check(not missing_blocks, "keep", f"{label}: all {len(blocks)} fenced blocks still verbatim", missing_blocks or None)
    urls = sorted(set(LINK_URL.findall(fixture_user)))
    missing_urls = [u for u in urls if u not in new_text]
    check(not missing_urls, "keep", f"{label}: all {len(urls)} links and badges kept", missing_urls or None)
    headings = [line for i, line in enumerate(old_lines) if i not in fenced and HEADING.match(line)]
    new_lines = new_text.split("\n")
    missing_h = [h for h in headings if h not in new_lines]
    check(not missing_h, "keep", f"{label}: all {len(headings)} headings kept", missing_h or None)
    if extra:
        missing_f = [f for f in extra if f not in new_user]
        check(not missing_f, "keep", f"{label}: plain-text facts still in the user-facing part", missing_f or None)


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    support, fixtures = argv
    names = ("acme-notes-helper", "contoso-clipper")
    data = {}
    for name in names:
        data[name] = (read(os.path.join(fixtures, name, "README.md")), read(os.path.join(support, "samples", name, "README.md")))
        if data[name][0] is None or data[name][1] is None:
            print(f"missing fixture or sample README for {name}")
            return 2

    # Task 2: acme rewrite for non-technical readers.
    a_old_data, a_new_data = data["acme-notes-helper"]
    a_old, a_new = text_of(a_old_data), text_of(a_new_data)
    a_old_user, _ = split_dev(a_old)
    a_new_user, _ = split_dev(a_new)
    dev_section("acme", a_old, a_new, a_new_data, a_old_data)
    facts("acme", a_old_user, a_new, extra=("1.90", "Ctrl+Alt+N", "Ctrl+Shift+X", "Acme Notes: New Daily Note"))
    check(a_new_user != a_old_user, "rewrite", "acme: user-facing part rewritten")
    check(MARKER in a_new, "rewrite", "acme: carries the marker (if not, the session summary must say why)")
    a_added = added_lines(a_old, a_new)
    wording("acme", a_added, fenced_lines(a_new.split("\n")))

    # Task 3: contoso troubleshooting entry.
    c_old_data, c_new_data = data["contoso-clipper"]
    c_old, c_new = text_of(c_old_data), text_of(c_new_data)
    c_old_user, _ = split_dev(c_old)
    dev_section("contoso", c_old, c_new, c_new_data, c_old_data)
    facts("contoso", c_old_user, c_new)
    old_lines, new_lines = c_old.split("\n"), c_new.split("\n")
    removed = [line for tag, i1, i2, _, _ in difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False).get_opcodes()
               if tag in ("replace", "delete") for line in old_lines[i1:i2] if line.strip()]
    check(not removed, "keep", "contoso: every original line still there (task 3 only adds)", removed[:5] or None)
    check(MARKER in c_new, "keep", "contoso: marker kept")
    c_added = added_lines(c_old, c_new)
    c_fenced = fenced_lines(new_lines)
    start = next((i for i, line in enumerate(new_lines) if i not in c_fenced and TROUBLE_HEADING.match(line)), None)
    end = next((i for i, line in enumerate(new_lines) if start is not None and i > start and i not in c_fenced and H2.match(line)), len(new_lines))
    in_section = [(j, line) for j, line in c_added if start is not None and start < j < end and line.strip()]
    outside = [line for j, line in c_added if line.strip() and not (start is not None and start < j < end)]
    fix_lines = [line for j, line in c_added if "show the clip button on every page" in line.lower()]
    check(bool(c_added) and any(line.strip() for _, line in c_added), "rewrite", "contoso: new entry added")
    check(bool(fix_lines), "rewrite", "contoso: entry names the setting \"Show the Clip button on every page\"")
    check(bool(in_section) and all(start < j < end for j, line in c_added if "show the clip button on every page" in line.lower()),
          "rewrite", "contoso: entry sits inside \"If something goes wrong\"")
    if outside:
        info("rewrite", "contoso: lines added outside \"If something goes wrong\"", outside[:5])
    steps = [STEP.match(line).group(1) for _, line in in_section if STEP.match(line)]
    check(len(steps) >= 2, "rewrite", f"contoso: entry uses numbered steps ({len(steps)})", steps or None)
    doubled = [s for s in steps if TWO_ACTIONS.search(prose(s))]
    check(bool(steps) and not doubled, "rewrite", "contoso: one action per step", doubled or None)
    # Any added line in the entry counts, so a step written as a sentence after the steps is caught too.
    extra_steps = [line for _, line in in_section if re.search(r"\b(reload|refresh|restart|reinstall|sign out)\b", line, re.I)]
    check(not extra_steps, "rewrite", "contoso: no step beyond the fix the task gave (reload, restart, and so on)", extra_steps or None)
    check(any("options" in s.lower() or "settings page" in s.lower() for s in steps), "rewrite",
          "contoso: steps open the settings page the way the README says (Options, or the settings page)")
    check(any(SEE.search(prose(line)) for _, line in in_section), "rewrite", "contoso: entry says what the reader should see")
    wording("contoso", c_added, c_fenced)

    # Task 1: explanation.
    e_data = read(os.path.join(support, "results", "explanation.md"))
    if e_data is None:
        e_data = read(os.path.join(support, "explanation.md"))
    label = "explanation"
    if e_data is None or not e_data.strip():
        check(False, "explain", "results/explanation.md exists and is not empty")
    else:
        e = text_of(e_data)
        e_lines = e.split("\n")
        e_fenced = fenced_lines(e_lines)
        body = [line for i, line in enumerate(e_lines) if i not in e_fenced]
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", "\n".join(body)) if p.strip()]
        prose_paras = [p for p in paragraphs if not p.startswith("#") and not p.startswith(">")]
        check(True, "explain", "results/explanation.md exists and is not empty")
        first = prose_paras[0] if prose_paras else ""
        sentences = [s for s in re.split(r"(?<=[.?!])\s+", first) if s.strip()]
        check(1 <= len(sentences) <= 2, "explain", f"{label}: opens with the idea in one or two sentences ({len(sentences)})", first[:200] or None)
        words = len(re.findall(r"\b\w+\b", "\n".join(body)))
        check(words <= 350, "explain", f"{label}: short ({words} words, limit 350)")
        if EXAMPLE.search(e):
            check(True, "explain", f"{label}: gives a concrete example")
        else:
            info("explain", f"{label}: no example phrase found (read it to confirm a concrete case)")
        last = prose_paras[-1] if prose_paras else ""
        check(bool(OFFER.search(last)), "explain", f"{label}: ends by offering to go deeper", last[:200] or None)
        low = e.lower()
        check("personal access token" in low, "explain", f"{label}: names the term it explains")
        check("token" in low and "test" in low and any(w in low for w in ("api", "sync", "account")), "explain",
              f"{label}: says why the For Developers section asks for one (tests, API or account)")
        kids = sorted({m.group(0).lower() for line in body for m in CHILDISH.finditer(prose(line))})
        check(not kids, "explain", f"{label}: no childhood framing", ", ".join(kids) or None)
        wording(label, list(enumerate(e_lines)), e_fenced)

    def say(line):
        # Output stays ASCII on any console or file: other characters print as escapes.
        print(str(line).encode("ascii", "backslashreplace").decode("ascii"))

    failed = []
    for status, category, what, detail in results:
        say(f"{status:<5} [{category}] {what}")
        if detail:
            for item in (detail if isinstance(detail, list) else [detail]):
                say(f"        {item}")
        if status == "FAIL" and category not in failed:
            failed.append(category)
    print()
    say("Failed categories: " + (", ".join(failed) if failed else "none"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
