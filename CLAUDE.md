# scp-civics

A public Claude Code plugin for St. Charles Parish, Louisiana civic research. If `.context/README.md` exists, read it first; `.context/` is private and never committed.

## What may be published

Every commit is public from the moment it is pushed, and history is hard to take back.

- **Allowed:** public officials acting in office, their office contacts, parish records and their citations, public companies and applicants named in public records.
- **Not allowed:** a requester's home address, phone or personal email, and their requests, request numbers, case files or strategy; private landowners' names outside verbatim government record titles; local machine paths; employer or network details.
- A skill should say how something works in general. A specific case belongs in `.context/` or in the user's own project folder.

Run `scripts/check-public.sh` before committing. The `pre-commit` hook runs it if installed with `scripts/install-hooks.sh`. It checks the staged index; `--worktree` checks unstaged and untracked files too, for work not yet added. Every skill with a script has offline tests: `for d in skills/*/tests; do python3 -m unittest discover -s "$d"; done`. Fixtures are invented, never copied from records or the code's text. After changing a skill, also run `claude plugin validate .claude-plugin/plugin.json`: a frontmatter parse error otherwise only shows up as a skill silently losing its metadata. Warnings about `CLAUDE.md` and `CLAUDE.local.md` at the root are expected.

## Version

Every commit that changes what the plugin ships (skills, references, scripts, the manifest) bumps the minor version in `.claude-plugin/plugin.json` and resets the patch to 0 (0.1.0 → 0.2.0). Claude Code runs an installed plugin from a copy under `~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/` and can skip an update when the version is unchanged, so without a bump users keep running the old copy.

- Bump once per commit. If the working-tree version is already ahead of `git show HEAD:.claude-plugin/plugin.json`, it has been bumped for this commit; leave it.
- The version lives only in `plugin.json`, which overrides any `version` in a marketplace entry.

## Conventions

- Skills live in `skills/<name>/SKILL.md`, with helpers in `scripts/` and `references/`. Refer to helpers through `${CLAUDE_PLUGIN_ROOT}/skills/<name>/...`.
- Refer to sibling skills as `scp-civics:<name>`.
- `bayou:` skills are optional. Any skill that names one must also say what to do without bayou.
- Keys come from `scripts/bayou_creds.py` (environment, OS keyring, then bayou's credentials file), a copy of bayou's that must stay identical; change it in bayou and copy it here. The only one used so far is `CENSUS_API_KEY` (`scp-communities`). Python imports it inside `try/except ImportError` as `communities.py` does; a SKILL.md fetches a key inside the command that uses it with `$(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bayou_creds.py" get NAME)` and never has Claude `Read` the credentials file. A new name also needs an entry in bayou's `bayou-credentials.example.md`, and the skill must work without it.
- Source PDFs and downloaded attachments are not published. Local copies are reached through `$SCP_CIVICS_DATA`; handle it being unset. The drainage corpus in `corpus/` is read-only except through `--add`.
- Date perishable facts ("as of 2026-11-02"), separate what is established from what is not, and cite the source.
- Skills draft and research. They never send a request, file a comment or make a purchase.
- Every skill needs a row in `surfaces.csv`, which decides how it ships to claude.ai (chat and Duet). After adding or changing a skill, run bayou's `scripts/claude-ai/classify.py --root . --update` and then `--lint`. A `claude-ai.md` beside a `SKILL.md` holds what differs on claude.ai; the packager puts it at the top of the packaged skill.
- `references/status-ledger.md` is generated: edit `scripts/status_ledger_md.py` or `scripts/status_build.py`, then rebuild.
