#!/usr/bin/env bash
# verify_split.sh -- post-split verification for the context-kit-split skill.
#
# Two checks that otherwise get hand-written on every run:
#
#   links      Resolve every relative markdown link in the given files (or the
#              whole tree) and report any whose target file is missing. This is
#              the Phase 6 "all cross-references resolve" check.
#
#   preserved  Confirm a moved section survived verbatim. Compares a line range
#              from the ORIGINAL file against the NEW file and reports any
#              substantive original line not found verbatim in the new file.
#              Blank lines and table separators (|---|) are ignored. Lines that
#              are "missing" because Phase 5 intentionally re-pointed a cross-file
#              reference (e.g. "Step 4 above" -> "Step 4 in [deploy.md]") will be
#              listed too -- that's by design: the script surfaces every diff so a
#              human confirms each absence is an intended repoint, not a dropped
#              line. An empty report means a pure, no-edits move.
#
# Exit status is non-zero if any broken link is found (links) or any original
# line is missing (preserved), so the script can gate an autonomous loop.
#
# Usage:
#   verify_split.sh links [file_or_dir ...]          # default: . (recursive *.md)
#   verify_split.sh preserved <orig.md> <start>:<end> <new.md>
#
# Examples:
#   verify_split.sh links docs/ README.md CLAUDE.md
#   verify_split.sh preserved CLAUDE.md.orig 29:255 docs/changelog.md

set -uo pipefail

die() { echo "verify_split: $*" >&2; exit 2; }

# ---------------------------------------------------------------------------
# links: check that every relative [..](*.md) target resolves to a real file
# ---------------------------------------------------------------------------
cmd_links() {
  local targets=("$@")
  [ ${#targets[@]} -eq 0 ] && targets=(".")

  # Gather the markdown files to scan.
  local files=()
  local t
  for t in "${targets[@]}"; do
    if [ -d "$t" ]; then
      while IFS= read -r f; do files+=("$f"); done \
        < <(find "$t" -name '*.md' -not -path '*/node_modules/*')
    elif [ -f "$t" ]; then
      files+=("$t")
    else
      echo "  (skipping non-existent path: $t)" >&2
    fi
  done
  [ ${#files[@]} -eq 0 ] && die "no markdown files found to scan"

  local broken=0 checked=0 f link target base resolved
  for f in "${files[@]}"; do
    base="$(dirname "$f")"
    # Pull link targets out of ](...) -- one per line.
    while IFS= read -r link; do
      [ -z "$link" ] && continue
      # Skip external schemes and pure-anchor links.
      case "$link" in
        http://*|https://*|mailto:*|\#*|//*) continue ;;
      esac
      # Only verify markdown-file links; strip any #anchor.
      target="${link%%#*}"
      [ -z "$target" ] && continue
      case "$target" in
        *.md) ;;
        *) continue ;;
      esac
      checked=$((checked+1))
      if [ "${target:0:1}" = "/" ]; then
        resolved="$target"                 # absolute-from-root (rare)
      else
        resolved="$base/$target"           # relative to the linking file
      fi
      if [ ! -f "$resolved" ]; then
        echo "  BROKEN: $f -> $link  (resolved: $resolved)"
        broken=$((broken+1))
      fi
    done < <(grep -oE '\]\([^)]+\)' "$f" | sed -E 's/^\]\(//; s/\)$//')
  done

  echo "  checked $checked markdown link(s) across ${#files[@]} file(s); $broken broken."
  [ "$broken" -eq 0 ]
}

# ---------------------------------------------------------------------------
# preserved: confirm original[start:end] lines survive verbatim in new file
# ---------------------------------------------------------------------------
cmd_preserved() {
  [ $# -eq 3 ] || die "usage: preserved <orig.md> <start>:<end> <new.md>"
  local orig="$1" range="$2" new="$3"
  [ -f "$orig" ] || die "original file not found: $orig"
  [ -f "$new" ]  || die "new file not found: $new"
  case "$range" in *:*) ;; *) die "range must be START:END (e.g. 29:255)";; esac
  local start="${range%%:*}" end="${range##*:}"

  local missing=0 substantive=0 line
  while IFS= read -r line; do
    # Ignore blank lines and pure markdown table separators.
    local trimmed="${line#"${line%%[![:space:]]*}"}"
    [ -z "$trimmed" ] && continue
    case "$trimmed" in
      \|---*|---|===*) continue ;;
    esac
    substantive=$((substantive+1))
    # Exact, fixed-string, whole-line-substring match in the new file.
    if ! grep -qF -- "$line" "$new"; then
      echo "  MISSING (verify it's an intended Phase-5 repoint, not a drop):"
      echo "    | $line"
      missing=$((missing+1))
    fi
  done < <(sed -n "${start},${end}p" "$orig")

  echo "  $substantive substantive line(s) checked; $missing not found verbatim in $new."
  [ "$missing" -eq 0 ]
}

# --------------------------------- dispatch --------------------------------
[ $# -ge 1 ] || die "usage: $0 {links|preserved} ..."
sub="$1"; shift
case "$sub" in
  links)     cmd_links "$@" ;;
  preserved) cmd_preserved "$@" ;;
  *) die "unknown subcommand '$sub' (expected: links | preserved)" ;;
esac
