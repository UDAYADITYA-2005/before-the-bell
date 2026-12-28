@AGENTS.md

## Claude Code

### Who does what

| Subagent | Use it for | Owns these files |
|---|---|---|
| `data-engineer` | Downloads, caching, the unseen-years lock | `btb/config.py`, `btb/data.py` |
| `strategy-builder` | Factors, decisions, backtest engine, metrics | `btb/factors.py`, `btb/decide.py`, `btb/engine.py`, `btb/metrics.py` |
| `evidence-builder` | Fairness and luck tests, seal, command line | `btb/evidence.py`, `btb/seal.py`, `run.py` |
| `report-builder` | HTML report, README, one page | `btb/report.py`, `README.md`, `docs/` |
| `backtest-auditor` | Hunting for hidden mistakes. Read-only | Nothing |
| `debugger` | One failing test or one wrong number at a time | Whatever the fix needs |
| `code-tutor` | Explaining the code and practising the live call. Read-only | Nothing |

### How to delegate

- Name the subagent. A vague request may start a generic copy of this conversation instead.
- Give each one its files, its SPEC section and its finish line. It hasn't seen this conversation.
- Run two at once only when their files don't overlap. The table above is the check.
- Subagents run in the background. Don't edit their files or run the full tests until they report back.
- Don't use worktrees here. One folder with separate owners is simpler.
- Ask for a short answer: files changed, last test line, open questions.
- After any subagent finishes, run `python -m pytest -q` yourself before you commit.

### When something breaks

1. Send one problem to `debugger`, with the exact command and output.
2. If two attempts fail, stop. Tell the human what you know and what you don't.
3. If AI caused the bug, add a line to `AI_LOG.md`.

### When the human asks "explain"

Use `code-tutor`. Short sentences, no jargon, one file at a time.
