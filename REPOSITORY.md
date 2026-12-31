# Maintaining this ruleset

This repository distributes Markdown instructions, a project guide template and an optional offline Python utility.
The root AGENTS.md routes tasks to agent-rules/. Keep the topic files and routing table in sync.
Edit templates/REPOSITORY.md for downstream projects. This file is specific to the distribution.

For manual installation and updates, follow the [README](README.md). No runtime is required.

For distribution validation and automated tests, use Python 3.10+ with the standard library.
From the root run the following checks.

1. `python3 scripts/rules.py manifest` after intentional package changes. Inspect the checksum diff.
2. `python3 scripts/rules.py verify`
3. `python3 -m unittest discover -s tests -v`

Keep the license intact. Never include private vault paths or credentials. Use synthetic test projects.
CI has read-only contents access. Knowledge integration is disabled for this repository by default.
