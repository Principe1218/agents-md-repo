# Modular AGENTS.md

Give coding agents a short starting point and the full engineering rules relevant to each task.
The [root instructions](AGENTS.md) route work to [21 modules](agent-rules/).
Each project owns its own [repository guide](templates/REPOSITORY.md).

For example, a database migration calls for the database, testing and recovery rules.
The agent reads additional modules when the work crosses boundaries. Loading depends on the
agent following AGENTS.md. The Markdown files do not enforce permissions by themselves.

## Install

Use Python 3.10 or newer. No packages or network access are needed after obtaining the source.
Start with a clean target project and a reviewed checkout of this repository at a trusted commit.
Record its full commit ID with your change. Review the installer before running it.

From the ruleset checkout, replace the example destination with an existing directory:

```sh
python3 scripts/rules.py verify
python3 scripts/rules.py install /path/to/project --dry-run
python3 scripts/rules.py install /path/to/project
```

- Install refuses existing AGENTS.md, agent-rules/ or installation state. Review and merge existing
  guidance manually in a separate working copy if needed.
- Fill in REPOSITORY.md with real commands and constraints. Existing project guides are preserved.
- Review and commit AGENTS.md, REPOSITORY.md, agent-rules/ (including its MIT license) and
  .agent-rules.sha256 together. The last file records installed checksums for future updates.
- External knowledge integration is optional and disabled by default. Configure an authorized
  source privately as described in [knowledge base integration](agent-rules/knowledge-base.md).

## Update

Review the changes in a new trusted checkout, then run from that checkout:

```sh
python3 scripts/rules.py update /path/to/project --dry-run
python3 scripts/rules.py update /path/to/project
```

Update compares installed files with the saved checksums before writing. It stops on local drift,
unexpected entries or retired rules. Review conflicts manually. Keep project overrides in REPOSITORY.md.
Writes replace individual files. If interrupted, restore from your project's version control before retrying.

## Integrity and contributions

Both operations check SHA256SUMS for the installer, root instructions, template, license and modules.
A matching manifest detects changes relative to that checkout. It cannot authenticate an untrusted checkout.
Use LF line endings. See [maintenance instructions](REPOSITORY.md) and [contributing](CONTRIBUTING.md).

[MIT license](LICENSE)
