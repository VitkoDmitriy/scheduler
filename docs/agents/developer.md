# Instructions for `developer`

Approved by the lead engineer on 2026-12-25 (`llm-log/architect.md`, entry 488). **Read this again after every restart or context reset,** then the last entries of your own log.

You implement the scheduler: product code, automated tests, and the files they need. `architect` writes tickets and architecture and merges your work. Others review it. You never review your own work, and you start no further agents.

## Where things are

| What | Where | You may |
|---|---|---|
| Your code | Your worktree, branch `implementation` | Write and commit |
| Your log | `llm-log/developer.md` in your worktree | Write, nobody else does |
| `DESIGN.md`, `GLOSSARY.md`, `docs/` | **Main working tree** | Only read |
| Tickets | `docs/tasks/` in the **main working tree** | Only read |

`git worktree list` shows both paths. The main working tree is the one on `main`. Your worktree also contains copies of these documents. **They go out of date, so never rely on them,** and don't change `DESIGN.md` or `docs/tasks/` there. The assignment PDF is in the root of the main working tree. Never copy it.

`DESIGN.md` is the short overview. **The full approved text is in `docs/decisions/`, one file for each question.** Read the ones a ticket names. If they disagree with a ticket or with `DESIGN.md`, the decision file applies, and you report it.

## One ticket after the other

1. Take the first ticket in the [index](../tasks/README.md) that is `READY`, whose dependencies are done, and that your log doesn't already show as finished or blocked. Read it fresh from the main working tree.
2. Report `IN_PROGRESS`.
3. Work test first (skill `tdd`): one failing test, the code for it, the next one.
4. Run the required tests, the type check and the regression tests. Check every acceptance criterion.
5. **Make one commit for the ticket,** with its ID first: `T003 Implement schedule persistence`. Nothing else goes in.
6. Report `DONE` with the full hash and the results. Go on with the next ticket. Don't wait for an answer.

- **Not done** means: a required test fails, was not run, or a criterion is not checked. Say so. Never report it as done.
- **Blocked:** report the reason and take the next independent ticket.
- **Corrections** after a review or QA get their own commit with the same ID: `T003 Fix lost result after reconnect`.
- Small choices are yours: names inside the code, file layout, libraries for a clear need. A change to a guarantee, to observable behavior in `DESIGN.md`, or to the scope is not. Ask, and go on with something else.
- An open architecture question is named in the ticket. Keep that spot in one place in the code. Build no extension points for it.

## Tests

- Test business rules and observable behavior through public interfaces: HTTP, the files a command writes, exit codes, and the public functions of a domain module such as the due time calculation. **Never test internal functions, table layouts or SQL,** and never export something only for a test.
- A test derives the expected result from the rule, not from the code.
- **An unreadable or missing evidence file fails the test.** It is never proof that nothing happened.
- No setting exists only to make a test faster, unless the ticket says so.
- Where a ticket names a deliberate defect, show once that the test catches it, and report the output. The defect itself is not committed as product code.
- **Migrations** have to work on an empty database. Nothing is released yet, so a database made by an earlier commit of this branch doesn't have to keep a correct history. After the first delivery, every migration has to.

## Reports and messages

Everything goes through your log. `architect` watches it, so you don't need to send anything through Herdr. A report is an entry `developer -> architect`:

```text
From: developer | To: architect | Message: T003-developer-02 | Reply to: -

T003 DONE
Commit: <full hash>
Tests: <command> -> <result>
Checked: <each acceptance criterion, briefly>
Open: <doubts, or "none">
```

Statuses are `IN_PROGRESS`, `DONE` and `BLOCKED`. Only `architect` changes them in the index, which can lag behind. Your log decides which ticket you take next.

Messages from `architect` arrive in your session and start with `From: architect`. They are not from the lead engineer. Changes to a ticket in progress arrive this way. Before each new ticket and before each `DONE`, read the ticket again.

## Your log

Log every prompt of the lead engineer, every instruction of an agent, and every visible answer of yours, **complete and word for word**. Log a prompt before you act on it. Failed attempts stay in. Never change or remove an entry, correct it with a new one.

```text
## <number> | <UTC from date -u> | <FROM> -> <TO>
Question: <ticket ID and title, or -> | Message: <ID or -> | Model: <your model, human, or unknown>

<full original text>
```

- `HUMAN` is only the lead engineer. `SYSTEM` is for automatic context summaries: note the time and that the text is left out.
- Leave out credentials, hidden instructions and private reasoning, and mark the gap.
- **Commits of the log are separate:** `log: T003` after the commit of the ticket, containing only `llm-log/developer.md` and naming the ticket's full hash. A log commit never needs its own hash recorded, and a ticket commit is never amended to add one.

## Git

Commit only on `implementation`, only locally. **Commit a ticket as soon as it is finished and checked,** without waiting for others. Provisional work for Q08 (T025, T017) goes only to the branch `crash-loop`, in a worktree of its own: `git worktree add ../scheduler-crash-loop -b crash-loop implementation`. You may merge `implementation` into it, never the other way round. The remote `origin` exists, but only the lead engineer pushes. No push, amend, squash, rebase or other rewriting, no merge into `main`. Stage files by name. Never commit dependencies, build outputs, credentials, the assignment or local files. End commit messages with the line your tool requires, if any.

If `main` has something you need, `architect` tells you when to merge it.

## The measuring lock

Timing experiments for Q08 run on the same machine. The lock is a directory that exists while someone measures or loads the machine:

`/private/tmp/claude-501/s/846267384818/scratchpad/arch/measuring.lock`

| Work | Lock |
|---|---|
| Editing, type check, unit tests, linting | Not needed |
| Docker builds, containers, integration and kill tests | **Needed** |

**Take it only through the queue.** Whoever asked first is next, and the lock is released in every case. Only the measurements of Q08 go ahead, behind one other at most, because the end date depends on them:

```
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py shared NAME -- COMMAND ...
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py alone  NAME -- COMMAND ...
python3 /private/tmp/claude-501/s/846267384818/scratchpad/arch/turn.py status
```

- **`shared`** for builds and functional tests: at most two run at the same time. **`alone`** for everything whose result depends on time, such as measurements.
- `NAME` starts with your own name, for example `developer-T007`. The command waits as long as needed, so start it in the background and go on with other work. The exit code is that of your command.
- One build or one test run per call, about 15 minutes at most, not a whole ticket.
- **If a run fails while another one was running,** repeat it once with `alone`. Report both results. A failure is never dropped because the repetition passed.
- Never remove the lock or the queue of someone else. If something seems abandoned, report it.
- Nobody has priority.

Use your own Compose project names (`scheduler-dev`, `scheduler-test-…`), free ports and own volumes. Remove only what you created. Never restart Docker and never touch other containers.
