# PFD Repository Agent Guidelines

## 1. Documentation Separation (Human vs. Agent)
- **`README.md` is for Humans (Strictly Zero Unprompted Edits):** Foundational theory for software engineers, written plainly. Zero granular operational runbook directions (which belong exclusively in skills), zero AI-prompt checklists, zero YAML frontmatter. **NEVER modify `README.md` unless the user explicitly commands it.**
- **Skills are for AI Agents:** `skills/pfd/SKILL.md` is the single PFD entry point. Its linked references provide the design rationale, examples, and audit workflow.
- **Never Mirror Blindly:** Never copy-paste content between `README.md` and skills. Each speaks to its distinct audience.

## 2. Core Architectural Invariants (PFD)
- **Always Apply PFD:** For software architecture, boundary definitions, audits, refactorings, and reviews, read `skills/pfd/SKILL.md` and load the references relevant to the task. Use `/pfd` where that skill is installed.

## 3. The Refinement Cycle: Correction -> Proposal -> Sharpen (Never Blindly Append)
- **Root-Cause Correction:** When gaps, omissions, or smells are identified, diagnose the fundamental structural cause calmly. Zero panic edits, zero blind reverts, zero knee-jerk patches.
- **Ultra-Concise Proposal First:** State intent in 1–2 crisp sentences or bullets before touching workspace state. Strictly zero code dumps or text previews before editing.
- **Sharpen, Don't Blindly Append:** When updating skills, rules, or docs, improve and densify existing statements within their strict line budgets. Never blindly append lines or destroy hard-won prior instructions in the name of reckless "improving".

## 4. Skill Synchronization
- **Repository Skill:** `skills/pfd/` contains the complete distributable skill, including its references and optional scanner.
- **Sync Tool:** Use `python scripts/sync-pfd.py update-repo` to pull live edits to `pfd`, or `python scripts/sync-pfd.py install` to install the repo copy into Antigravity. Verify with `python scripts/sync-pfd.py check`.

## 5. Git Workflow & Immediate Commits
- **Commit Immediately on Every Sync or Update:** Never leave synced skills or documentation uncommitted in the working tree. Immediately create a clean, descriptive git commit upon completing any sync, architectural refinement, or skill update.
- **Pre-Commit Audit:** Before committing, perform a rigorous audit of all user requirements. Honestly confirm whether every point was captured, or openly identify any omission.
