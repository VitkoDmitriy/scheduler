## Working on this repository

- Begin with [README.md](README.md), then [DESIGN.md](DESIGN.md), which says where to find what in the code. If DESIGN.md and a file in `docs/decisions/` disagree, the decision file counts.
- Before a commit: `npm run check` and `npm test`. After a change of behavior also `npm run test:all`, which needs Docker and about 15 minutes.
- Don't edit `llm-log/`, except for adding entries, and don't rewrite the history of Git.

**Everything below was written for the agents that built this project.** It names roles, branches, scripts and folders that exist only on the machine where that happened. It stays as a record of how the work was done.

## Agent skills

### Issue tracker

Development tickets are in `docs/tasks/`, start with its `README.md`. Other issues and specs live as local markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels, recorded as a `Status:` line in each ticket file. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

### Research and verification

Who researches, who reproduces, and how measurements are kept apart. See `docs/agents/research.md`.

### Architecture workflow

How deep each question is investigated, review rounds, and research in parallel. Read it before any architecture work. See `docs/agents/workflow.md`.

### Development

If you are `developer`: read `docs/agents/developer.md` before anything else, also after every restart. It says where the current tickets and documents are, how to commit, log and report, and when to take the measuring lock.

### QA

If you are `qa`: read `docs/agents/qa.md` before anything else, also after every restart. It says what to test against, where to work, how to report and what not to touch.
