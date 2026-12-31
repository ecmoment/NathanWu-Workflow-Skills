#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$SCRIPT_DIR/skills"
MARKER_FILE=".nw-workflow-skills-manifest"
PACKAGE_ID="NathanWuWorkflowSkills"
TARGET="all"
CUSTOM_DIR=""
ONLY="all"
FORCE=0
DRY_RUN=0

NW_SKILLS=(
  nw-subtask
  nw-plan
  nw-parallel
  nw-batch
  nw-team
  nw-loop
  nw-verify
  nw-review
  nw-harden
  nw-sync-md
  nw-handoff
  nw-retro
  nw-hunt
)

EXT_SKILLS=(
  design-principles
  project-goals
  empirical-research
)

usage() {
  cat <<'EOF'
Usage: ./uninstall.sh [options]

Removes ONLY verified unmodified entries installed by NathanWuWorkflowSkills.
Unmanaged same-name skills and locally edited/augmented copies are preserved unless --force is passed.

Options:
  --target <codex|claude|gemini|agents|all>  Runtime target (default: all)
  --dir <path>                               Uninstall from a custom skills directory
  --only <all|nw|ext>                        Skill set to remove (default: all 16)
  --force                                    Force remove managed entries even if locally modified
  --dry-run                                  Show planned removals without modifying disk
  -h, --help                                 Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="${2:-}"; shift 2 ;;
    --dir) CUSTOM_DIR="${2:-}"; shift 2 ;;
    --only) ONLY="${2:-}"; shift 2 ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "[ERROR] Unknown argument: $1" >&2; usage >&2; exit 1 ;;
  esac
done

SELECTED_SKILLS=()
case "$ONLY" in
  all) SELECTED_SKILLS=("${NW_SKILLS[@]}" "${EXT_SKILLS[@]}") ;;
  nw)  SELECTED_SKILLS=("${NW_SKILLS[@]}") ;;
  ext) SELECTED_SKILLS=("${EXT_SKILLS[@]}") ;;
  *) echo "[ERROR] Invalid --only: $ONLY (expected all|nw|ext)" >&2; exit 1 ;;
esac

DEST_DIRS=()
if [[ -n "$CUSTOM_DIR" ]]; then
  DEST_DIRS+=("$CUSTOM_DIR")
else
  case "$TARGET" in
    codex)  DEST_DIRS+=("$HOME/.codex/skills") ;;
    claude) DEST_DIRS+=("$HOME/.claude/skills") ;;
    gemini) DEST_DIRS+=("$HOME/.gemini/config/skills") ;;
    agents) DEST_DIRS+=("$HOME/.agents/skills") ;;
    all)
      DEST_DIRS+=(
        "$HOME/.agents/skills"
        "$HOME/.codex/skills"
        "$HOME/.claude/skills"
        "$HOME/.gemini/config/skills"
      )
      ;;
    *) echo "[ERROR] Invalid --target: $TARGET" >&2; exit 1 ;;
  esac
fi

sha256_of() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    sha256sum "$1" | awk '{print $1}'
  fi
}

resolve_dir() {
  if [[ -d "$1" ]]; then
    (cd -P "$1" && pwd)
  else
    printf '%s\n' "$1"
  fi
}

compute_dir_manifest() {
  local dir="$1"
  (
    cd -P "$dir"
    LC_ALL=C find . -type f ! -name "$MARKER_FILE" ! -path '*/__pycache__/*' ! -name '*.pyc' | sort | while IFS= read -r rel; do
      rel="${rel#./}"
      printf 'file:%s=%s\n' "$rel" "$(sha256_of "$rel")"
    done
  )
}

can_remove_entry() {
  local dst="$1"
  local skill="$2"
  local expected_src="$SKILLS_SRC/$skill"

  if [[ -L "$dst" ]]; then
    local link_target
    link_target="$(readlink "$dst")"
    [[ "$link_target" == "$expected_src" ]] && return 0
    return 1
  fi

  if [[ -d "$dst" && -f "$dst/$MARKER_FILE" ]]; then
    grep -q "^package=$PACKAGE_ID$" "$dst/$MARKER_FILE" 2>/dev/null || return 1
    grep -q "^skill=$skill$" "$dst/$MARKER_FILE" 2>/dev/null || return 1
    if [[ "$FORCE" -eq 1 ]]; then
      return 0
    fi
    local recorded actual
    recorded="$(grep '^file:' "$dst/$MARKER_FILE" || true)"
    actual="$(compute_dir_manifest "$dst")"
    [[ -n "$recorded" && "$recorded" == "$actual" ]] && return 0
    return 2
  fi

  return 1
}

for dest in "${DEST_DIRS[@]}"; do
  resolved_dest="$(resolve_dir "$dest")"
  if [[ "$resolved_dest" == "$SKILLS_SRC" || "$resolved_dest" == "$SCRIPT_DIR" ]]; then
    echo "[ERROR] Refusing to uninstall from repository source directory: $dest" >&2
    exit 1
  fi
  removed=0
  skipped=0
  for skill in "${SELECTED_SKILLS[@]}"; do
    dst="$dest/$skill"
    if [[ ! -L "$dst" && ! -d "$dst" ]]; then
      continue
    fi
    rc=0
    can_remove_entry "$dst" "$skill" || rc=$?
    if [[ "$rc" -eq 0 ]]; then
      if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "[DRY-RUN] remove $dst"
      else
        rm -rf "$dst"
      fi
      removed=$((removed + 1))
    elif [[ "$rc" -eq 2 ]]; then
      echo "[SKIP] Preserved locally modified copy: $dst (use --force to remove)" >&2
      skipped=$((skipped + 1))
    else
      echo "[SKIP] Preserved unmanaged same-name entry: $dst" >&2
      skipped=$((skipped + 1))
    fi
  done
  echo "[OK] Removed $removed managed skill entries ($ONLY) from $dest (preserved $skipped unmanaged/modified)"
done
