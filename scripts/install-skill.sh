#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILL_SRC="${PROJECT_DIR}/skill/omnivoice-tts"
CODEX_SKILLS_DIR="/Users/maxazure/.codex/skills"
SKILL_LINK="${CODEX_SKILLS_DIR}/omnivoice-tts"

if [[ ! -d "${SKILL_SRC}" ]]; then
  echo "Skill source not found: ${SKILL_SRC}" >&2
  exit 2
fi

mkdir -p "${CODEX_SKILLS_DIR}"

if [[ -L "${SKILL_LINK}" ]]; then
  current_target="$(readlink "${SKILL_LINK}")"
  if [[ "${current_target}" == "${SKILL_SRC}" ]]; then
    echo "Already installed: ${SKILL_LINK} -> ${SKILL_SRC}"
    exit 0
  fi
  backup="${SKILL_LINK}.backup-$(date +%Y%m%d%H%M%S)"
  mv "${SKILL_LINK}" "${backup}"
  echo "Moved existing symlink to: ${backup}"
elif [[ -e "${SKILL_LINK}" ]]; then
  backup="${SKILL_LINK}.backup-$(date +%Y%m%d%H%M%S)"
  mv "${SKILL_LINK}" "${backup}"
  echo "Moved existing skill to: ${backup}"
fi

ln -s "${SKILL_SRC}" "${SKILL_LINK}"
echo "Installed: ${SKILL_LINK} -> ${SKILL_SRC}"
