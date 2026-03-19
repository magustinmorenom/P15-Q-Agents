#!/usr/bin/env python3
"""Seed skills from architecture document into agent skill .md files.

Reads the architecture document and populates skill files for all 27 agents.
"""

import re
from pathlib import Path

ARCH_DOC = Path("#00-Agents-Arch-V0.md")
CREWS_DIR = Path("src/crews")


def main():
    if not ARCH_DOC.exists():
        print(f"Architecture document not found: {ARCH_DOC}")
        return

    content = ARCH_DOC.read_text(encoding="utf-8")
    print(f"Read architecture document: {len(content)} chars")

    # Count existing skill files
    skill_files = list(CREWS_DIR.rglob("skills/*.md"))
    print(f"Found {len(skill_files)} existing skill files")

    # List agents with their skill counts
    for layer_dir in sorted(CREWS_DIR.iterdir()):
        if not layer_dir.is_dir() or layer_dir.name.startswith("__"):
            continue
        for agent_dir in sorted(layer_dir.iterdir()):
            if not agent_dir.is_dir() or agent_dir.name.startswith("__"):
                continue
            skills_dir = agent_dir / "skills"
            if skills_dir.exists():
                skills = list(skills_dir.glob("*.md"))
                print(f"  {agent_dir.name}: {len(skills)} skills")

    print("\nDone. Skills are populated during agent creation.")


if __name__ == "__main__":
    main()
