#!/usr/bin/env python3
"""context-kit-check: read-only audit of a CLAUDE.md + docs/ context kit.

Usage:
    python3 check_kit.py [KIT_ROOT]      # KIT_ROOT defaults to the current directory

The kit root is the directory that contains CLAUDE.md. The script reads files only --
it never writes, moves, or deletes anything. Exit code is 0 when there are no hard
failures (version mismatch, broken links, suspected secrets, out-of-order changelog)
and 1 otherwise; orphans and other advisories never fail the run.
"""
import os
import re
import sys
import glob
import datetime

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")

TODAY = datetime.date.today()


def rel(p):
    try:
        return os.path.relpath(p, ROOT)
    except ValueError:
        return p


results = []  # list of (severity, message); severity in FAIL/WARN/INFO/OK


def add(sev, msg):
    results.append((sev, msg))


def read(path):
    return open(path, encoding="utf-8", errors="replace").read()


def strip_code(text):
    """Remove fenced and inline code so command/regex examples are not read as links."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    return text


def parse_date(s):
    """Return a datetime.date for an ISO YYYY-MM-DD string, or None."""
    try:
        return datetime.date.fromisoformat(s)
    except (ValueError, TypeError):
        return None


claude = os.path.join(ROOT, "CLAUDE.md")
if not os.path.isfile(claude):
    print("ERROR: no CLAUDE.md at kit root: %s" % ROOT)
    print("Pass the kit root (the directory containing CLAUDE.md) as an argument.")
    sys.exit(2)

claude_txt = read(claude)
docs = os.path.join(ROOT, "docs")
md_files = [claude] + sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True))


# ---- Check 1: CLAUDE.md Version == top changelog row -------------------------------
def find_version(text):
    m = re.search(r"^\*{0,2}\s*Version:?\s*\*{0,2}\s*:?\s*v?([0-9]+\.[0-9]+)", text, re.M | re.I)
    return m.group(1) if m else None


cver = find_version(claude_txt)
changelog = os.path.join(docs, "changelog.md")
changelog_txt = read(changelog) if os.path.isfile(changelog) else None
if cver is None:
    add("WARN", "Check1 version: no 'Version:' header found in CLAUDE.md.")
elif changelog_txt is None:
    add("INFO", "Check1 version: CLAUDE.md Version %s; no docs/changelog.md to compare." % cver)
else:
    m = re.search(r"^\|\s*([0-9]+\.[0-9]+)\s*\|", changelog_txt, re.M)
    top = m.group(1) if m else None
    if top is None:
        add("WARN", "Check1 version: CLAUDE.md Version %s; no version row found in changelog.md." % cver)
    elif top == cver:
        add("OK", "Check1 version: CLAUDE.md Version %s matches changelog top row." % cver)
    else:
        add("FAIL", "Check1 version: CLAUDE.md Version %s != changelog top row %s "
                    "(concurrency red flag -- reconcile before writing)." % (cver, top))


# ---- Check 2: runbook registration -------------------------------------------------
rb_dir = os.path.join(docs, "runbooks")
if os.path.isdir(rb_dir):
    unref = []
    for f in sorted(glob.glob(os.path.join(rb_dir, "*.md"))):
        n = os.path.basename(f)
        if n.endswith("-lessons.md"):
            base = n[:-len("-lessons.md")] + ".md"
            if not os.path.isfile(os.path.join(rb_dir, base)):
                add("WARN", "Check2 registration: lessons file %s has no base runbook %s." % (n, base))
            continue
        if claude_txt.count(n) < 1:
            unref.append(n)
    if unref:
        add("FAIL", "Check2 registration: runbook(s) not referenced in CLAUDE.md: " + ", ".join(unref))
    else:
        add("OK", "Check2 registration: every runbook is referenced in CLAUDE.md.")
else:
    add("INFO", "Check2 registration: no docs/runbooks/ directory.")


# ---- Check 3: relative link resolution ---------------------------------------------
link = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
broken = 0
checked = 0
for t in md_files:
    d = os.path.dirname(t)
    for m in link.finditer(strip_code(read(t))):
        u = m.group(1).strip()
        if u.startswith(("http://", "https://", "#", "mailto:")):
            continue
        if "<" in u or ">" in u:          # <PLACEHOLDER> token, not a real path
            continue
        p = u.split("#")[0].strip()
        if not p:
            continue
        checked += 1
        if not os.path.exists(os.path.normpath(os.path.join(d, p))):
            add("FAIL", "Check3 link: BROKEN  %s -> %s" % (rel(t), u))
            broken += 1
if broken == 0:
    add("OK", "Check3 links: all %d relative links resolve." % checked)


# ---- Check 4: orphans (advisory) ---------------------------------------------------
orphans = []
for f in sorted(glob.glob(os.path.join(docs, "**", "*.md"), recursive=True)):
    n = os.path.basename(f)
    if n == "README.md":
        continue
    referenced = claude_txt.count(n) > 0
    if not referenced:
        for g in md_files:
            if g != f and n in read(g):
                referenced = True
                break
    if not referenced:
        orphans.append(rel(f))
if orphans:
    add("WARN", "Check4 orphans (advisory -- wire in or retire): " + "; ".join(orphans))
else:
    add("OK", "Check4 orphans: none.")


# ---- Check 5: secret / hygiene scan ------------------------------------------------
secret_pats = [
    ("AWS access key id", re.compile(r"AKIA[0-9A-Z]{16}")),
    # require an actual value, so prose that merely mentions "SecretAccessKey" is not flagged
    ("AWS secret-key value", re.compile(r"(aws_secret_access_key|SecretAccessKey)[\"']?\s*[:=]\s*[\"']?([A-Za-z0-9/+]{20,})", re.I)),
    ("PEM private key/cert", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|-----BEGIN CERTIFICATE-----")),
    ("client/app secret", re.compile(r"(client_secret|clientSecret|app_secret|AppSecret)\s*[:=]\s*[\"']?([^\s\"'<>]{6,})", re.I)),
    ("password assignment", re.compile(r"(password|passwd)\s*[:=]\s*[\"']?([^\s\"'<>]{4,})", re.I)),
]


def is_placeholder(val):
    v = (val or "").strip()
    if not v:
        return True
    if v[0] in "$<%{":
        return True
    # ALL_CAPS_TOKEN / snake placeholders with no digits read as templated, not real
    if v == v.upper() and re.search(r"[A-Z]", v) and not re.search(r"\d", v):
        return True
    if v.lower() in ("password", "passwd", "changeme", "example", "redacted", "secret", "yourpassword"):
        return True
    return False


def is_textfile(f):
    if os.sep + ".git" + os.sep in f:
        return False
    try:
        with open(f, "rb") as fh:
            return b"\x00" not in fh.read(2048)
    except OSError:
        return False


secret_hits = []
all_files = [claude] + [f for f in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True) if os.path.isfile(f)]
for f in all_files:
    if not is_textfile(f):
        continue
    try:
        for i, line in enumerate(open(f, encoding="utf-8", errors="replace"), 1):
            for label, pat in secret_pats:
                m = pat.search(line)
                if not m:
                    continue
                if len(m.groups()) >= 2 and is_placeholder(m.group(2)):
                    continue
                secret_hits.append("%s:%d  [%s]  %s" % (rel(f), i, label, line.strip()[:100]))
    except OSError:
        continue
if secret_hits:
    add("FAIL", "Check5 secrets: possible committed secret(s) -- REVIEW each (false positives possible):\n    "
        + "\n    ".join(secret_hits[:40]))
else:
    add("OK", "Check5 secrets: no obvious committed secrets.")

leak = re.compile(r"/sessions/[A-Za-z0-9-]+/|/mnt/[A-Za-z]")
leaks = sorted({rel(t) for t in md_files if leak.search(strip_code(read(t)))})
if leaks:
    add("WARN", "Check5 mount-path leaks in prose (advisory): " + ", ".join(leaks))

artifacts = (glob.glob(os.path.join(ROOT, "**", ".DS_Store"), recursive=True)
             + glob.glob(os.path.join(ROOT, "**", "*.swp"), recursive=True))
if artifacts:
    add("WARN", "Check5 stray OS artifacts (trash, never rm): " + ", ".join(rel(a) for a in artifacts))


# ---- Check 6: date plausibility (CLAUDE.md + changelog rows) ------------------------
# A date is recorded as the conversation-START date (per the context-kit-capture
# convention), so it must never be in the future. This covers CLAUDE.md "Last Updated"
# and every date cell in changelog.md.
future_dates = []
m = re.search(r"Last Updated:?\s*\*{0,2}\s*:?\s*([0-9]{4}-[0-9]{2}-[0-9]{2})", claude_txt, re.I)
if m:
    d = parse_date(m.group(1))
    if d is None:
        add("WARN", "Check6 date: unparseable 'Last Updated' value %s." % m.group(1))
    elif d > TODAY:
        future_dates.append("CLAUDE.md 'Last Updated' %s" % d)
    else:
        add("OK", "Check6 date: CLAUDE.md 'Last Updated' %s is plausible." % d)
else:
    add("INFO", "Check6 date: no 'Last Updated' line in CLAUDE.md.")

if changelog_txt:
    for ds in re.findall(r"\b([0-9]{4}-[0-9]{2}-[0-9]{2})\b", changelog_txt):
        d = parse_date(ds)
        if d and d > TODAY:
            future_dates.append("changelog.md row dated %s" % ds)
if future_dates:
    add("WARN", "Check6 date: future date(s) found (record the conversation-start date, not capture time):\n    "
        + "\n    ".join(sorted(set(future_dates))))


# ---- Check 7: changelog ordering ---------------------------------------------------
# context-kit-capture inserts each new row in its correct reverse-chronological
# position (newest first). Verify version numbers -- and dates, when a date column is
# present -- are non-increasing down the table. An out-of-order row means a capture
# slotted its entry in the wrong place.
if changelog_txt:
    rows = []  # (version_tuple, date_or_None, raw_version_str)
    for line in changelog_txt.splitlines():
        m = re.match(r"^\|\s*v?([0-9]+)\.([0-9]+)\s*\|(.*)$", line)
        if not m:
            continue
        ver = (int(m.group(1)), int(m.group(2)))
        dm = re.search(r"\b([0-9]{4}-[0-9]{2}-[0-9]{2})\b", m.group(3))
        rows.append((ver, parse_date(dm.group(1)) if dm else None, "%s.%s" % (m.group(1), m.group(2))))
    ver_bad = []
    date_bad = []
    for i in range(1, len(rows)):
        if rows[i][0] > rows[i - 1][0]:
            ver_bad.append("%s above %s" % (rows[i - 1][2], rows[i][2]))
        if rows[i][1] and rows[i - 1][1] and rows[i][1] > rows[i - 1][1]:
            date_bad.append("%s above %s" % (rows[i - 1][1], rows[i][1]))
    if not rows:
        add("INFO", "Check7 ordering: no version rows parsed from changelog.md.")
    elif ver_bad or date_bad:
        parts = []
        if ver_bad:
            parts.append("versions out of order (newest should be on top): " + "; ".join(ver_bad))
        if date_bad:
            parts.append("dates out of order: " + "; ".join(date_bad))
        add("FAIL", "Check7 ordering: changelog.md -- " + " | ".join(parts))
    else:
        add("OK", "Check7 ordering: changelog.md rows are in reverse-chronological order (%d rows)." % len(rows))


# ---- Check 8: sessions directory conventions ---------------------------------------
# context-kit-capture writes docs/sessions/<session-date>-<slug>/notes.md, keyed to the
# conversation-start date so parallel sessions never share a folder. Verify each session
# dir has its notes.md manifest and that any leading date prefix parses and is not future.
sess_dir = os.path.join(docs, "sessions")
if os.path.isdir(sess_dir):
    subdirs = sorted(d for d in glob.glob(os.path.join(sess_dir, "*")) if os.path.isdir(d))
    if not subdirs:
        add("INFO", "Check8 sessions: docs/sessions/ exists but is empty.")
    else:
        missing_notes = []
        bad_dates = []
        undated = []
        for d in subdirs:
            name = os.path.basename(d)
            if not os.path.isfile(os.path.join(d, "notes.md")):
                missing_notes.append(rel(d))
            dm = re.match(r"^([0-9]{4}-[0-9]{2}-[0-9]{2})", name)
            if dm:
                pd = parse_date(dm.group(1))
                if pd is None:
                    bad_dates.append("%s (unparseable date)" % name)
                elif pd > TODAY:
                    bad_dates.append("%s (future date)" % name)
            else:
                undated.append(name)
        if missing_notes:
            add("WARN", "Check8 sessions: session dir(s) missing notes.md manifest: " + ", ".join(missing_notes))
        if bad_dates:
            add("WARN", "Check8 sessions: session dir date prefix issue(s): " + ", ".join(bad_dates))
        if undated:
            add("INFO", "Check8 sessions: session dir(s) without a YYYY-MM-DD date prefix "
                        "(convention is <session-date>-<slug>): " + ", ".join(undated))
        if not (missing_notes or bad_dates or undated):
            add("OK", "Check8 sessions: %d session dir(s) follow the <session-date>-<slug>/notes.md convention." % len(subdirs))
else:
    add("INFO", "Check8 sessions: no docs/sessions/ directory.")


# ---- Report ------------------------------------------------------------------------
order = {"FAIL": 0, "WARN": 1, "INFO": 2, "OK": 3}
results.sort(key=lambda r: order.get(r[0], 9))
print("\ncontext-kit-check  (kit root: %s)" % ROOT)
print("=" * 70)
for sev, msg in results:
    print("[%s] %s" % (sev, msg))
fails = sum(1 for s, _ in results if s == "FAIL")
warns = sum(1 for s, _ in results if s == "WARN")
print("=" * 70)
if fails:
    print("SUMMARY: %d FAIL, %d WARN. Hard failures present -- reconcile before writing." % (fails, warns))
else:
    print("SUMMARY: 0 FAIL, %d WARN. No hard failures; review any WARN/advisory items." % warns)
sys.exit(1 if fails else 0)
