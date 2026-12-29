#!/usr/bin/env bash
# Print completion candidates for ./band and karband.
# Lines are: word<TAB>description
# Usage: band-complete.sh <cword-index> <word0> <word1> ...
set -euo pipefail

# Primary commands (tab after ask/karband). Aliases resolve in flag lookup.
band_complete_emit() {
  printf '%s\t%s\n' "$1" "$2"
}

band_complete_commands() {
  band_complete_emit trust "trust this checkout's executable identity"
  band_complete_emit completion-install "opt in to installing shell completion"
  band_complete_emit check-clean "refuse dirty worktree"
  band_complete_emit start-work "branch agent/<work-id> + seed work/<work-id>/"
  band_complete_emit check-workstream "preconditions before implement"
  band_complete_emit confirm-intent "record human confirmation of intent and assumptions"
  band_complete_emit status "live/archived workstreams + later inbox"
  band_complete_emit refs "numeric workflow-reference lookup and migration"
  band_complete_emit traceability "structured spec-to-test evidence"
  band_complete_emit agent-checkpoint "save, read, or check an agent checkpoint"
  band_complete_emit verify "run checks; print commit SHA"
  band_complete_emit record-result "workstream provenance"
  band_complete_emit record-run "experiment provenance (SHA must be HEAD)"
  band_complete_emit sync "regenerate .cursor projections"
  band_complete_emit install "bind a repository to shared Karband"
  band_complete_emit session "load shared workflow and repository additions"
  band_complete_emit stage "load a shared stage and repository additions"
  band_complete_emit unbind "remove managed bindings; keep project settings"
  band_complete_emit update "update shared defaults from a reviewed revision"
  band_complete_emit upgrade "refresh band-owned files from the local Karband package"
  band_complete_emit prepare "show independent Community Skill guidance"
  band_complete_emit setup "tracker/MCP wizard (repo must already be Karband-based)"
  band_complete_emit help "this help text"
  band_complete_emit completion "print bash|zsh tab-completion snippet"
  band_complete_emit -h "help"
  band_complete_emit --help "help"
}

# Canonical name for aliases.
band_complete_canon() {
  case "$1" in
    start) echo start-work ;;
    check|check-workstream) echo check-workstream ;;
    record) echo record-result ;;
    install-band) echo install ;;
    upgrade-band) echo upgrade ;;
    prepare-skills) echo prepare ;;
    sync-cursor-binding) echo sync ;;
    check-clean-worktree) echo check-clean ;;
    *) echo "$1" ;;
  esac
}

band_complete_flags_for() {
  case "$(band_complete_canon "$1")" in
    check-clean)
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    start-work)
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    check-workstream)
      band_complete_emit --allow-dirty "skip the clean-tree check"
      band_complete_emit --acceptance "validate final spec-to-test evidence"
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    agent-checkpoint)
      band_complete_emit save "write an operational checkpoint from stdin"
      band_complete_emit read "print an operational checkpoint"
      band_complete_emit due "print whether a checkpoint is due"
      band_complete_emit --work-id "<id>  required"
      band_complete_emit --actor "coordinator|child  required"
      band_complete_emit --assignment-id "<id>  required for child"
      band_complete_emit --status "running|waiting|interrupted|complete  save only"
      ;;
    confirm-intent)
      band_complete_emit --work-id "<id>  required"
      band_complete_emit --response "<exact human response>  required"
      ;;
    status)
      band_complete_emit --work-id "<id>  one workstream"
      band_complete_emit --json "machine-readable rows"
      band_complete_emit --later-only "parked .later/ cards only"
      band_complete_emit --work-only "workstreams only"
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    refs|references)
      band_complete_emit show "resolve one qualified numeric reference"
      band_complete_emit status "compact owner inventory or one version"
      band_complete_emit impact "assess source and candidate captures"
      band_complete_emit decide "record reviewed impact evidence"
      band_complete_emit migrate "apply explicit legacy mappings"
      band_complete_emit export "export trusted records and objects"
      band_complete_emit import "verify against local catalog authority"
      ;;
    verify)
      band_complete_emit --fresh "execute checks even when retained evidence applies"
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    record-result)
      band_complete_emit --work-id "<id>  required"
      band_complete_emit --commit-sha "<sha>  required"
      band_complete_emit --result "<text>  required"
      band_complete_emit --notes "<text>"
      ;;
    record-run)
      band_complete_emit --run-id "<id>  required"
      band_complete_emit --commit-sha "<sha>  must be HEAD"
      band_complete_emit --metric "<value>  required"
      band_complete_emit --notes "<text>"
      band_complete_emit --out "<dir>  default results/<run-id>"
      ;;
    sync)
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    install)
      band_complete_emit --dry-run "print paths; copy nothing"
      band_complete_emit --force "overwrite existing band-owned files"
      band_complete_emit --skip-prepare "skip prepare and sync in the target"
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    upgrade)
      band_complete_emit --prepare "compatibility flag; skills are user-managed"
      band_complete_emit --help "help"
      ;;
    prepare)
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    setup)
      band_complete_emit --help "usage without a TTY"
      ;;
    self-install)
      band_complete_emit --source "<git-url-or-path>"
      band_complete_emit --ref "<branch-or-tag>"
      band_complete_emit --prefix "<dir>  default ~/.local"
      band_complete_emit --here "also overlay the kit into cwd"
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
    completion)
      band_complete_emit bash "eval this in bash"
      band_complete_emit zsh "eval this in zsh"
      ;;
    help)
      ;;
    *)
      band_complete_emit -h "help"
      band_complete_emit --help "help"
      ;;
  esac
}

band_complete_value_flags() {
  case "$(band_complete_canon "$1")" in
    status|record-result) printf '%s\n' --work-id --commit-sha --result --notes ;;
    record-run) printf '%s\n' --run-id --commit-sha --metric --notes --out ;;
    upgrade) printf '%s\n' --version --source ;;
    self-install) printf '%s\n' --source --ref --prefix ;;
  esac
}

band_complete_already_used() {
  local word="$1"
  shift
  local w
  for w in "$@"; do
    [[ "$w" == "$word" ]] && return 0
  done
  return 1
}

band_print_completions() {
  local cword="${1:-1}"
  shift || true
  local -a words=()
  if [[ $# -gt 0 ]]; then
    words=("$@")
  fi

  if [[ "$cword" -le 1 ]]; then
    band_complete_commands
    if [[ "${words[0]:-}" == *karband ]]; then
      band_complete_emit self-install "install karband from a reviewed full-commit checkout"
    fi
    return 0
  fi

  local sub="${words[1]:-}"
  local prev=""
  if [[ "$cword" -ge 1 && $((cword - 1)) -lt ${#words[@]} ]]; then
    prev="${words[$((cword - 1))]:-}"
  fi

  local vf
  vf="$(band_complete_value_flags "$sub" || true)"
  if [[ -n "$prev" && -n "$vf" ]] && printf '%s\n' "$vf" | grep -qx -- "$prev"; then
    case "$prev" in
      --out|--source)
        band_complete_emit __PATH__ "path"
        ;;
      --work-id)
        local d
        if [[ -d work ]]; then
          for d in work/*/; do
            [[ -d "$d" ]] || continue
            band_complete_emit "$(basename "${d%/}")" "workstream"
          done
        fi
        ;;
    esac
    return 0
  fi

  local line word desc
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    word="${line%%	*}"
    desc="${line#*	}"
    [[ "$word" == "$line" ]] && desc=""
    if [[ "$word" == -* ]] && band_complete_already_used "$word" "${words[@]:2}"; then
      continue
    fi
    band_complete_emit "$word" "$desc"
  done < <(band_complete_flags_for "$sub")

  # install's remaining positional is a repo path
  if [[ "$(band_complete_canon "$sub")" == install ]]; then
    band_complete_emit __PATH__ "target git repo"
  fi
}

if [[ "${BASH_SOURCE[0]:-}" == "$0" ]]; then
  band_print_completions "$@"
fi
