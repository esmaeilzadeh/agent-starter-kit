#!/usr/bin/env bash
# List workstreams from agent/* and maintenance/* refs, plus default-branch archives.
set -euo pipefail

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "status: not a git repository" >&2
  exit 2
fi
cd "$(git rev-parse --show-toplevel)"

WORK_ID=""
WORK_ID_SET=0
JSON=0
LATER_ONLY=0
WORK_ONLY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --references)
      ROOT="$(git rev-parse --show-toplevel)"
      exec "$BAND_RUNTIME/_band/scripts/references.sh" status
      ;;
    --work-id)
      WORK_ID_SET=1
      if [[ $# -lt 2 || "$2" == -* ]]; then
        shift
      else
        WORK_ID="$2"
        shift 2
      fi
      ;;
    --json) JSON=1; shift ;;
    --later-only) LATER_ONLY=1; shift ;;
    --work-only) WORK_ONLY=1; shift ;;
    -h|--help)
      cat <<'EOF'
Usage: ./band status [--work-id <id>] [--json] [--later-only] [--work-only] [--references]

Live workstreams are inferred from local agent/* and maintenance/* refs (no checkout).
Archived workstreams are work/* on the default branch with no matching live work branch.
Later cards are committed .later/*.md from develop (or origin/develop) on every checkout. --later-only / --work-only print one inventory.
--references prints the coherent numeric reference inventory.
EOF
      exit 0
      ;;
    *) echo "status: unknown arg $1" >&2; exit 2 ;;
  esac
done

if [[ "$LATER_ONLY" -eq 1 && "$WORK_ONLY" -eq 1 ]]; then
  echo "status: --later-only and --work-only are mutually exclusive" >&2
  exit 2
fi
if [[ "$LATER_ONLY" -eq 1 && "$WORK_ID_SET" -eq 1 ]]; then
  echo "status: --work-id does not apply to later" >&2
  exit 2
fi
if [[ "$WORK_ID_SET" -eq 1 && -z "$WORK_ID" ]]; then
  echo "status: --work-id requires an id" >&2
  exit 2
fi

export BAND_STATUS_WORK_ID="$WORK_ID"
export BAND_STATUS_JSON="$JSON"
export BAND_STATUS_LATER_ONLY="$LATER_ONLY"
export BAND_STATUS_WORK_ONLY="$WORK_ONLY"

python3 - <<'PY'
import json, os, re, subprocess, sys

def git(*args, check=True):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"git {' '.join(args)} failed")
    return r.stdout

def default_branch():
    head = git("symbolic-ref", "refs/remotes/origin/HEAD", check=False).strip()
    if head.startswith("refs/remotes/origin/"):
        name = head.split("/", 3)[-1]
        if subprocess.run(["git", "show-ref", "--verify", "--quiet", f"refs/heads/{name}"]).returncode == 0:
            return name
    for name in ("main", "master"):
        if subprocess.run(["git", "show-ref", "--verify", "--quiet", f"refs/heads/{name}"]).returncode == 0:
            return name
    return git("rev-parse", "--abbrev-ref", "HEAD").strip()

def blob(ref, path):
    r = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return r.stdout

def section_after(text, heading):
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(rf"^##\s+{re.escape(heading)}\s*$", line, re.I):
            start = i + 1
            break
    if start is None:
        return ""
    body = []
    for line in lines[start:]:
        if re.match(r"^##\s+", line):
            break
        body.append(line)
    return "\n".join(body)

def meaningful(text):
    if not text:
        return False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("<!--") or line.startswith("-->"):
            continue
        if re.fullmatch(r"<[^>]+>", line):
            continue
        if re.fullmatch(r"[-*]\s*([.…]+|\.\.\.)?", line):
            continue
        # band explore-map template boilerplate
        if line.startswith("**Contract:**"):
            continue
        return True
    return False

def has_task_row(text):
    for raw in text.splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 2 or all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if cells[0].casefold() in {"task id", "task", "id"}:
            continue
        if cells[0] and cells[1]:
            return True
    return False

def sha_in(text):
    return bool(re.search(r"\b[0-9a-f]{7,40}\b", text or "", re.I))

def artifacts(ref, work_id):
    base = f"work/{work_id}"
    explore = blob(ref, f"{base}/explore-map.md")
    intent = blob(ref, f"{base}/intent.md")
    plan = blob(ref, f"{base}/plan.md")
    review = blob(ref, f"{base}/review.md")
    result = blob(ref, f"{base}/result.json")
    acceptance = blob(ref, f"{base}/acceptance.md")
    out = {
        "work_dir": blob(ref, base) is not None or any(
            x is not None for x in (explore, intent, plan, review, result, acceptance)
        ),
        "explore_handoff": meaningful(section_after(explore or "", "Handoff to Intent")),
        "intent": meaningful(section_after(intent or "", "What")),
        "plan": meaningful(section_after(plan or "", "Approach"))
            or has_task_row(section_after(plan or "", "Work breakdown")),
        "review": meaningful(section_after(review or "", "Review verdict")),
        "result": False,
        "result_sha": "",
        "accepted": False,
        "accepted_sha": "",
    }
    if result:
        try:
            doc = json.loads(result)
            sha = str(doc.get("commit_sha") or "")
            out["result"] = bool(sha)
            out["result_sha"] = sha
        except json.JSONDecodeError:
            out["result"] = False
    if acceptance:
        acc = section_after(acceptance, "Accepted commit SHA")
        out["accepted"] = sha_in(acc)
        m = re.search(r"\b[0-9a-f]{7,40}\b", acc or "", re.I)
        out["accepted_sha"] = m.group(0) if m else ""
    return out

def stage(art):
    if not art["work_dir"]:
        return "missing-work"
    if art["accepted"]:
        return "accepted"
    if art["result"]:
        return "recorded"
    if art["review"]:
        return "reviewed"
    if art["plan"]:
        return "planned"
    if art["intent"]:
        return "intent"
    if art["explore_handoff"]:
        return "explored"
    return "seeded"

def tip(ref):
    return git("rev-parse", "--short", ref).strip()

def is_ancestor(commit, onto):
    r = subprocess.run(
        ["git", "merge-base", "--is-ancestor", commit, onto],
        capture_output=True, text=True,
    )
    return r.returncode == 0

def warnings_for(wid, ref, default, st, life):
    if life != "live":
        return []
    if st not in ("seeded", "explored", "intent"):
        return []
    if (ref.startswith("maintenance/")
            and blob(ref, f"work/{wid}/engineering-model.json") is None
            and blob(ref, f"work/{wid}/inner-loop/tasks.yaml") is None):
        return []
    mb = subprocess.run(
        ["git", "merge-base", default, ref],
        capture_output=True, text=True,
    )
    if mb.returncode != 0:
        return []
    names = git("diff", "--name-only", mb.stdout.strip(), ref).splitlines()
    prefix = f"work/{wid}/"
    for path in names:
        p = path.strip()
        if not p:
            continue
        if p.startswith(prefix) or p.startswith("specs/"):
            continue
        return ["code-without-plan"]
    return []

def integration_branch(fallback):
    for ref in ("refs/heads/develop", "refs/remotes/origin/develop"):
        if subprocess.run(["git", "show-ref", "--verify", "--quiet", ref]).returncode == 0:
            return ref
    return fallback

def later_cards(ref):
    listed = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", ref, "--", ".later"],
        capture_output=True, text=True,
    )
    if listed.returncode != 0:
        return []
    names = [
        path[len(".later/"):]
        for path in listed.stdout.splitlines()
        if path.startswith(".later/") and path.endswith(".md")
        and path != ".later/README.md" and "/" not in path[len(".later/"):]
    ]
    out = []
    for name in sorted(names, key=lambda s: s.encode("utf-8")):
        posix = f".later/{name}"
        content = subprocess.run(
            ["git", "show", f"{ref}:{posix}"],
            capture_output=True, text=True, errors="replace",
        )
        title = ""
        if content.returncode == 0:
            for raw in content.stdout.splitlines():
                line = raw.rstrip("\n")
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
        out.append({"slug": name[:-3], "title": title, "path": posix})
    return out

def print_later_block(cards):
    print("later:")
    print(f"{'SLUG':<28} TITLE")
    for c in cards:
        print(f"{c['slug']:<28} {c['title']}")

want = os.environ.get("BAND_STATUS_WORK_ID") or ""
as_json = os.environ.get("BAND_STATUS_JSON") == "1"
later_only = os.environ.get("BAND_STATUS_LATER_ONLY") == "1"
work_only = os.environ.get("BAND_STATUS_WORK_ONLY") == "1"

work_refs = []
for line in git("for-each-ref", "--format=%(refname:short)", "refs/heads/agent", "refs/heads/maintenance").splitlines():
    name = line.strip()
    if not name.startswith(("agent/", "maintenance/")):
        continue
    wid = name.split("/", 1)[1]
    if not wid:
        continue
    work_refs.append((wid, name))

default = default_branch()
live_refs = [(wid, name) for wid, name in work_refs if not is_ancestor(name, default)]
live_ids = {w for w, _ in live_refs}
archive_ids = []
ls = subprocess.run(["git", "ls-tree", "-d", "--name-only", f"{default}:work"], capture_output=True, text=True)
if ls.returncode == 0:
    for name in ls.stdout.splitlines():
        wid = name.strip()
        if wid and wid not in live_ids:
            archive_ids.append(wid)

rows = []
for wid, ref in live_refs:
    if want and wid != want:
        continue
    art = artifacts(ref, wid)
    st = stage(art)
    rows.append({
        "work_id": wid,
        "life": "live",
        "branch": ref,
        "tip": tip(ref),
        "stage": st,
        "artifacts": art,
        "warnings": warnings_for(wid, ref, default, st, "live"),
    })
for wid in archive_ids:
    if want and wid != want:
        continue
    art = artifacts(default, wid)
    rows.append({
        "work_id": wid,
        "life": "archived",
        "branch": default,
        "tip": tip(default),
        "stage": stage(art),
        "artifacts": art,
        "warnings": [],
    })

cards = later_cards(integration_branch(default))
if later_only:
    later_out = cards
elif work_only or want:
    later_out = []
else:
    later_out = cards
ws = [] if later_only else rows

if as_json:
    print(json.dumps({"default_branch": default, "workstreams": ws, "later": later_out}, indent=2))
    sys.exit(0)

if later_only:
    if not later_out:
        print("status: no later cards on the integration branch")
        sys.exit(0)
    print_later_block(later_out)
    sys.exit(0)

if not rows:
    if want:
        print(f"status: no workstream '{want}' (no agent/{want}, maintenance/{want}, or archived work/{want} on {default})")
    else:
        print(f"status: no live agent/* or maintenance/* branches; no archived work/* on {default}")
    if later_out:
        print()
        print_later_block(later_out)
    sys.exit(0)

print(f"status: default={default}")
print(f"{'LIFE':<10} {'WORK-ID':<28} {'STAGE':<14} {'BRANCH':<28} {'TIP':<10} {'WARN':<20} ARTIFACTS")
for row in rows:
    art = row["artifacts"]
    flags = []
    if art["explore_handoff"]:
        flags.append("handoff")
    if art["intent"]:
        flags.append("intent")
    if art["plan"]:
        flags.append("plan")
    if art["review"]:
        flags.append("review")
    if art["result"]:
        flags.append("result")
    if art["accepted"]:
        flags.append("accept")
    mark = ",".join(flags) if flags else "-"
    warn = ",".join(row.get("warnings") or []) or "-"
    print(f"{row['life']:<10} {row['work_id']:<28} {row['stage']:<14} {row['branch']:<28} {row['tip']:<10} {warn:<20} {mark}")
if later_out:
    print()
    print_later_block(later_out)
PY
