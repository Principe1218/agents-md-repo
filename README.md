# Modular AGENTS.md

Give AI coding agents reusable engineering standards across languages and toolchains.
The [root instructions](AGENTS.md) set priorities such as security first and simplicity by
default. Your project guide supplies local facts. [22 rule modules](agent-rules/) keep
detailed requirements available without putting every topic into every task's context.

The agent starts with AGENTS.md and REPOSITORY.md, matches the task to rows in the
routing table and reads every matching module. For a documentation edit, it reads
`documentation.md`. If the task expands to changing a CI workflow, it adds `git-cicd.md` and
any other applicable rules. Unrelated modules stay out of context. This depends on the
agent discovering the instructions, reading local files and following the table.
Markdown alone cannot enforce permissions or guarantee selective loading.

The [TypeScript standard](agent-rules/typescript.md) applies only when working with
TypeScript or TSX files. Other tasks skip it, even in a project that uses TypeScript.

Choose [manual installation](#manual-installation-recommended) for standalone copies,
[a Git submodule](#git-submodule) to share pinned standards across projects, or
[optional Python automation](#optional-python-automation) to manage copied files.

## Manual installation (recommended)

The framework is entirely Markdown. Once you have a local copy, installation and use
require no runtime, package manager, installation state, network service or upstream access.
You can use a file manager and text editor, including in an air-gapped environment.

1. Choose a trusted revision of [this repository](https://github.com/Principe1218/agents-md-repo).
   Download and extract the ZIP for that commit, or clone the repository and check out
   the full commit ID. Record that ID with your project change. For offline use, transfer
   the reviewed copy through your approved channel.
2. Review the instructions and start with a clean project or backup. If paths overlap,
   compare and merge in a separate working copy. Preserve existing instructions, local
   rules and license notices. Keep LF line endings.
3. Copy these files relative to your project's root. Use the **template** for the project
   guide. The distribution's root REPOSITORY.md is for maintainers.

| Source | Required destination | Purpose |
| --- | --- | --- |
| [AGENTS.md](AGENTS.md) | `AGENTS.md` | Always-applicable instructions and routing table |
| [agent-rules/](agent-rules/) | `agent-rules/` | Complete directory with all 22 modules |
| [templates/REPOSITORY.md](templates/REPOSITORY.md) | `REPOSITORY.md` | Your project guide |
| [LICENSE](LICENSE) | `agent-rules/LICENSE` | MIT copyright and permission notice |

Replace the guide's prompts with verified project structure, commands, checks and constraints.
If you already have a guide, merge relevant prompts into it and retain your project details.
[Knowledge base integration](agent-rules/knowledge-base.md) is optional and off by default.
If enabled, document the authorized source alias and scope in the guide. Keep private
locations and credentials out of version control.

### Verify without Python

- Open the installed AGENTS.md and follow its REPOSITORY.md link to your project guide.
- Compare the routing table with the local directory in both directions. Check that all
  22 modules are present, readable and referenced. For example, the testing row should
  lead to `agent-rules/testing.md`.
- Compare the copied files and MIT notice with the reviewed source. Confirm that every
  difference is intentional. Review and save the instructions and notice together.

### Update manually

Obtain a new trusted revision as above. Compare it with the previously recorded revision
and your installed files. Merge changes to AGENTS.md, the modules and the MIT notice
together. Check added, renamed and retired rules against the table before removing any
old files. Review template changes separately and keep your customized REPOSITORY.md.
Repeat the manual checks and record the new full commit ID.

## Git submodule

Use a submodule to review and version standards separately from project code. Git tracks
the exact standards commit in the parent project. Once initialized, the instructions work
offline without Python, symlinks, installer state or access to the upstream repository.

### Set up a project

From a clean project root, choose a reviewed full commit ID that includes the loader.
Replace `FULL_COMMIT_ID` below. Use an approved local mirror URL for air-gapped setup.

```sh
git submodule add https://github.com/Principe1218/agents-md-repo.git .agent-standards
git -C .agent-standards checkout --detach FULL_COMMIT_ID
```

Copy these files once. Merge existing instructions by hand and preserve local requirements
and license notices. Leave the shared files and MIT license inside the submodule.

| Source under `.agent-standards/` | Project root |
| --- | --- |
| [templates/AGENTS.submodule.md](templates/AGENTS.submodule.md) | `AGENTS.md` |
| [templates/REPOSITORY.md](templates/REPOSITORY.md) | `REPOSITORY.md` (customize for your project) |

The root loader directs agents to the project's own guide and the shared routing table.
Keep one copy of the table. For example, TypeScript work loads
`.agent-standards/agent-rules/typescript.md`. Skip the submodule's maintenance guide,
templates, scripts and tests during ordinary project work. Scope unrelated searches,
formatters and test discovery to project files. Keep required security and integrity checks.

Review the loader, guide, submodule URL and staged commit before committing.

```sh
git add .gitmodules .agent-standards AGENTS.md REPOSITORY.md
git diff --cached --submodule=log
git commit -m "chore(standards): pin shared agent instructions"
```

### Initialize and verify

For a fresh clone with trusted submodule URLs, use `git clone --recurse-submodules PROJECT_URL`.
For an existing checkout, review `.gitmodules` and run the following from the project root
after cloning or pulling a changed pin. Preserve any local submodule work first.

```sh
git submodule update --init --checkout -- .agent-standards
git submodule status -- .agent-standards
```

A leading space indicates a matching revision. A minus sign means uninitialized, a plus
sign means a different commit and `U` indicates a conflict. Check that both loader links
open locally and compare the shared routing table with `.agent-standards/agent-rules/`.
Report missing instructions and pause dependent work until restored. For offline use,
prepare the initialized checkout before disconnecting or supply the pinned objects locally.

### Update the pin

Start with clean project and submodule working trees. Fetch from the reviewed source,
then select a new full commit ID explicitly.

```sh
git -C .agent-standards fetch origin
git -C .agent-standards checkout --detach FULL_COMMIT_ID
git diff --submodule=log -- .agent-standards
```

Review the changes, including any template differences. Merge relevant changes into the
project loader and guide, preserving local edits. Repeat the file checks, stage the new
pin with `git add .agent-standards` and stage any intentional project edits. Review the
staged diff and commit. To roll back, select the previous reviewed commit and reconcile
the project files. Avoid automatic branch tracking and the Python copy installer here.

## Optional Python automation

For scripted installation, updates or validation, use Python 3.10+ with the standard
library. The script, SHA256SUMS and tests stay in the distribution. Review the script
before running it. From the trusted checkout, substitute an existing, separate project
directory for `/path/to/project`.

```sh
python3 scripts/rules.py verify
python3 scripts/rules.py install /path/to/project --dry-run
python3 scripts/rules.py install /path/to/project
```

All three commands validate rule references and check the SHA-256 hashes of the installer,
root instructions, both templates, license and modules against [SHA256SUMS](SHA256SUMS).
The manifest detects changes relative to the checkout. It cannot authenticate the checkout.

Install refuses an existing AGENTS.md, agent-rules/ or state file. It preserves an existing
REPOSITORY.md. In a fresh project it copies the same instructions and notice as manual
installation. Customize the guide and commit the files together with `.agent-rules.sha256`,
which records checksums for automated updates. Agents never need this file.

### Update an automated installation

From a new reviewed, pinned checkout, preview the changes before applying them.

```sh
python3 scripts/rules.py update /path/to/project --dry-run
python3 scripts/rules.py update /path/to/project
```

Update requires the saved state. It checks AGENTS.md and the contents of agent-rules/
for local modifications, unexpected entries and retired files. Resolve conflicts manually.
Keep project-specific changes in REPOSITORY.md, which is outside the checksum state.
Writes replace individual files. If interrupted, restore the affected files from your
clean project snapshot before retrying.

For automated tests and manifest maintenance, see the [maintenance guide](REPOSITORY.md)
and [contributing instructions](CONTRIBUTING.md).
