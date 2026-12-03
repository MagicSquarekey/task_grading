#!/usr/bin/env bash
# Install the task-grading rule into a project or into user-level skill roots.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ADAPTERS="$SCRIPT_DIR/adapters"
SKILL="$SCRIPT_DIR/task-grading"

TARGET="$(pwd)"
SCOPE="project"
EDITORS="recommended"
DRY_RUN=0

usage() {
    cat <<'EOF'
Usage: ./install.sh [options]

  --target <dir>     Project root (default: current directory)
  --scope project|user
                     project = write rule files into the repo (default)
                     user    = install skills into ~/.zcode, ~/.claude, ~/.codex, ~/.agents
  --editors <list>   minimal | recommended | all | comma-separated names
                     project names: agents,cursor,copilot,claude,cline,roo,devin,
                                    windsurf,continue,kiro,trae,zed,aider,gemini
                     user names:    zcode,claude,codex,agents,devin,kiro,cline
  --dry-run          Print what would be written
  -h, --help         Show this help
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --target) TARGET="$2"; shift 2 ;;
        --scope) SCOPE="$2"; shift 2 ;;
        --editors) EDITORS="$2"; shift 2 ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
    esac
done

log() {
    if [ "$DRY_RUN" -eq 1 ]; then echo "[dry-run] $*"; else echo "[install] $*"; fi
}

install_file() {
    local src="$1" dst="$2"
    [ -f "$src" ] || { echo "Missing adapter: $src" >&2; exit 1; }
    log "file  $dst"
    [ "$DRY_RUN" -eq 1 ] && return 0
    mkdir -p "$(dirname "$dst")"
    cp -f "$src" "$dst"
}

install_dir() {
    local src="$1" dst="$2"
    [ -f "$src/SKILL.md" ] || { echo "Missing skill: $src" >&2; exit 1; }
    log "dir   $dst"
    [ "$DRY_RUN" -eq 1 ] && return 0
    mkdir -p "$dst"
    cp -R "$src/." "$dst/"
}

install_block() {
    local src="$1" dst="$2"
    [ -f "$src" ] || { echo "Missing adapter: $src" >&2; exit 1; }
    log "block $dst"
    [ "$DRY_RUN" -eq 1 ] && return 0
    mkdir -p "$(dirname "$dst")"
    local block tmp
    block="$(cat "$src")"
    if [ -f "$dst" ]; then
        tmp="$(mktemp)"
        awk 'BEGIN{s=0} /<!-- task-grading:start -->/{s=1; next} /<!-- task-grading:end -->/{s=0; next} s==0{print}' "$dst" > "$tmp"
        printf '\n%s\n' "$block" >> "$tmp"
        mv "$tmp" "$dst"
    else
        printf '%s\n' "$block" > "$dst"
    fi
}

install_project() {
    case "$1" in
        agents)   install_block "$ADAPTERS/AGENTS.md" "$TARGET/AGENTS.md" ;;
        cursor)   install_file  "$ADAPTERS/cursor/task-grading.mdc" "$TARGET/.cursor/rules/task-grading.mdc" ;;
        copilot)  install_file  "$ADAPTERS/copilot/task-grading.instructions.md" "$TARGET/.github/instructions/task-grading.instructions.md" ;;
        claude)   install_dir   "$SKILL" "$TARGET/.claude/skills/task-grading" ;;
        cline)    install_file  "$ADAPTERS/cline/task-grading.md" "$TARGET/.clinerules/task-grading.md" ;;
        roo)      install_file  "$ADAPTERS/roo/task-grading.md" "$TARGET/.roo/rules/task-grading.md" ;;
        devin)    install_file  "$ADAPTERS/devin/task-grading.md" "$TARGET/.devin/rules/task-grading.md" ;;
        windsurf) install_file  "$ADAPTERS/windsurf/task-grading.md" "$TARGET/.windsurf/rules/task-grading.md" ;;
        continue) install_file  "$ADAPTERS/continue/task-grading.md" "$TARGET/.continue/rules/task-grading.md" ;;
        kiro)     install_file  "$ADAPTERS/kiro/task-grading.md" "$TARGET/.kiro/steering/task-grading.md" ;;
        trae)     install_file  "$ADAPTERS/trae/task-grading.md" "$TARGET/.trae/rules/task-grading.md" ;;
        zed)      install_block "$ADAPTERS/zed/task-grading.rules" "$TARGET/.rules" ;;
        aider)    install_block "$ADAPTERS/aider/CONVENTIONS.md" "$TARGET/CONVENTIONS.md" ;;
        gemini)   install_block "$ADAPTERS/gemini/GEMINI.md" "$TARGET/GEMINI.md" ;;
        *) echo "Unknown editor '$1' - skipped" >&2 ;;
    esac
}

install_user() {
    case "$1" in
        zcode)  install_dir  "$SKILL" "$HOME/.zcode/skills/task-grading" ;;
        claude) install_dir  "$SKILL" "$HOME/.claude/skills/task-grading" ;;
        codex)  install_dir  "$SKILL" "$HOME/.codex/skills/task-grading" ;;
        agents) install_dir  "$SKILL" "$HOME/.agents/skills/task-grading" ;;
        devin)  install_file "$ADAPTERS/devin/task-grading.md" "$HOME/.devin/rules/task-grading.md" ;;
        kiro)   install_file "$ADAPTERS/kiro/task-grading.md" "$HOME/.kiro/steering/task-grading.md" ;;
        cline)  install_file "$ADAPTERS/cline/task-grading.md" "$HOME/Documents/Cline/Rules/task-grading.md" ;;
        *) echo "Unknown editor '$1' for user scope - skipped" >&2 ;;
    esac
}

resolve_editors() {
    case "$EDITORS" in
        minimal) echo "agents" ;;
        recommended)
            if [ "$SCOPE" = "project" ]; then
                echo "agents cursor copilot claude"
            else
                echo "zcode claude codex agents"
            fi
            ;;
        all)
            if [ "$SCOPE" = "project" ]; then
                echo "agents cursor copilot claude cline roo devin windsurf continue kiro trae zed aider gemini"
            else
                echo "zcode claude codex agents devin kiro cline"
            fi
            ;;
        *) echo "$EDITORS" | tr ',' ' ' ;;
    esac
}

if [ "$SCOPE" = "project" ]; then
    [ -d "$TARGET" ] || { echo "Target not found: $TARGET" >&2; exit 1; }
    TARGET="$(cd "$TARGET" && pwd)"
    echo "Target: $TARGET"
    for editor in $(resolve_editors); do install_project "$editor"; done
elif [ "$SCOPE" = "user" ]; then
    echo "Target: user profile ($HOME)"
    for editor in $(resolve_editors); do install_user "$editor"; done
else
    echo "Invalid scope: $SCOPE (use project or user)" >&2
    exit 1
fi

echo "Done. Restart the editor or start a new session to pick up the rule."
