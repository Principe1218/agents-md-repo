# Maintaining this ruleset

This repository distributes Markdown instructions, a project guide template and an optional offline Python utility.
The root AGENTS.md routes tasks to agent-rules/. Keep the topic files and routing table in sync.
Keep the downstream guide and submodule loader in templates/. This file is specific to the distribution.

For manual and Git submodule installation and updates, follow the [README](README.md). Neither requires Python.

For distribution validation and automated tests, use Python 3.10+ with the standard library.
The submodule integration test also needs Git and runs entirely locally.
Run the following checks from the root.

1. `python3 scripts/rules.py manifest` after intentional package changes. Inspect the checksum diff.
2. `python3 scripts/rules.py verify`
3. `python3 -m unittest discover -s tests -v`

Keep the license intact. Never include private vault paths or credentials. Use synthetic test projects.
CI has read-only contents access. Knowledge integration is disabled for this repository by default.
