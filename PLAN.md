# Run sheet: 28 December, 10:35 AM to 7:00 PM

You steer, Claude Code does the work. Paste the prompts as they are. Tick each box before you move on.

**Three deadlines, all IST**

| Time | What happens |
|---|---|
| **3:00 PM** | The early bonus ends. Aim to submit by 2:45 |
| **3:30 PM** | The market closes. The sealed decision must already be public |
| **7:00 PM** | The event ends. Only code pushed by then counts |

**The day**

| Time | Step | Finish line |
|---|---|---|
| 10:35 | 0. Select the problem and set up | Claude Code lists seven subagents |
| 10:55 | 1. Add the tested core | `46 passed` |
| 11:05 | 2. Real data | "Hold everything" matches the check in step 2 |
| 11:30 | 3. Audit, while you learn the code | No serious finding left |
| 12:10 | 4. Freeze, open the unseen years, seal | The sealed decision is public |
| 12:30 | 5. Write it up | The one-page PDF exists |
| 1:20 | 6. Record the video | The link opens in a private window |
| 2:10 | 7. Test like a judge | A fresh copy works from the README alone |
| 2:30 | 8. Submit | Confirmation seen by 2:45 |
| 3:00 | Break | Eat something |
| 3:20 | 9. Learn the code properly | You can explain every file |
| 3:50 | 10. Add today's close | The sealed file has an outcome |
| 4:10 | 11. Improve without changing a rule | Tests pass before every push |
| 6:30 | 12. Last push | Nothing after this |

Having subagents build the engine from nothing takes about 100 minutes, so you'd submit after 4:00 PM and miss the bonus. Those prompts are at the end if you still want them.

---

## Step 0. Select the problem and set up (20 minutes)

- [ ] On your private page, click **Select problem** and choose **Build a 5-Factor Trading Decision System**. You can't submit without this.
- [ ] Open **Submit project** without submitting. Note its fields, anything about the bonus, and whether you can edit an entry later.

Use the terminal for unzipping. Dragging files by hand can leave out hidden folders such as `.claude`.

- [ ] Go to the folder that holds the zip and your cloned repo, then run:

```
# macOS or Linux
unzip before-the-bell-kit.zip -d YOUR-REPO

# Windows PowerShell
Expand-Archive before-the-bell-kit.zip -DestinationPath YOUR-REPO -Force
```

- [ ] Then, inside `YOUR-REPO`:

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
git config core.hooksPath .githooks
git add -A
git commit -m "Add the plan, spec, rules and tests"
git push
claude
```

Start `claude` from the same terminal, so it uses the same Python. Accept the trust question.

- [ ] Paste:

> List the project subagents you can see and which files each one owns. Then tell me the timing rule from SPEC.md in one sentence. Don't write any code.

- [ ] You should see seven names. If not, check that `.claude/agents/` is in the folder where you started Claude Code.

---

## Step 1. Add the tested core (10 minutes)

- [ ] Unzip it into the repo the same way: `unzip -o tested-core.zip -d YOUR-REPO`, or on Windows `Expand-Archive tested-core.zip -DestinationPath YOUR-REPO -Force`.
- [ ] Run `python -m pytest -q` and expect `46 passed`.
- [ ] Add a line to `AI_LOG.md` saying that Claude wrote the engine. Then commit and push.

---

## Step 2. Real data (25 minutes)

> Run `python run.py fetch` and show me the data check. If more than 3 days are far from the index, stop and tell me. Then run `train`, `check`, `evidence` and `report`, one at a time. Show me each output. Don't change any setting.

- [ ] Check "hold everything" for 2012 to 2021. I got **about 15% a year with a largest drawdown of about −36%**. That line depends only on prices, so yours must be close. If it isn't, go to **Debugging**.
- [ ] My four-factor version, without contagion, made about 9% a year with a drawdown of about −11%. Yours will differ. If it beats holding, suspect a bug before you celebrate.
- [ ] Look at the crash table. It decides what you may claim. If the rules saved money on average in fewer than 4 of the 7 crashes, the claim fails abroad. **Say so.** Don't change the rules.
- [ ] Commit `data/raw` and `results/`, so judges can run it offline. Push.

---

## Step 3. Audit, while you learn the code (40 minutes)

Two terminals, both in your repo folder.

**Terminal 1, the audit:**

> Use **backtest-auditor** to review the whole project against SPEC.md and RULES.md. It must prove each finding with a command. Skip style.

**Terminal 2, your tutor.** Start it with `claude --agent code-tutor`. The whole session becomes the tutor, and it can't edit anything.

> Explain btb/engine.py to me as if I've never seen a backtest. Then ask me three questions, one at a time, and wait for each answer.

- [ ] Do the same for `factors.py` and `decide.py`. You need these for the video.
- [ ] When the audit is back, take each serious finding in terminal 1, one at a time:

> Use **debugger** on finding 1 only. Reproduce it, write a failing test, make the smallest fix, run all tests, and add a line to AI_LOG.md.

- [ ] Ignore anything that doesn't change a number or a claim.
- [ ] At 12:10, stop. Whatever is still open goes under "limits" in the README.

---

## Step 4. Freeze, open the unseen years, seal (20 minutes)

Do this by hand. Claude Code is blocked from the freeze and the final run on purpose.

```
git add -A
git commit -m "Freeze the rules"
git tag rules-frozen
git push
git push origin rules-frozen
python run.py final
python run.py seal
python run.py report
git add -A
git commit -m "Add the unseen years and the sealed decision"
git push
```

- [ ] Whatever it says is your result. Don't change a rule now.
- [ ] Compare it with "What would prove us right or wrong" in `RULES.md`.
- [ ] On GitHub, make a release called `Sealed decision, 28 December` and attach the file from `sealed/`. GitHub records the time.

The release must be public **before 3:30 PM**, or it proves nothing.

---

## Step 5. Write it up (50 minutes)

Start this, then do your own part while it runs:

> Use **report-builder** to finish README.md and docs/ONE_PAGE.md from the files in results/. Fill every bracket or delete the sentence. Lead with the result, even if it's bad. Keep the one page under 450 words.

- [ ] Meanwhile, rewrite `AI_LOG.md` in your own words. One more true entry: Claude's first plan missed the early bonus, and you caught it on your private page.
- [ ] Rewrite the first paragraph of the one page yourself.
- [ ] Export the one page as a PDF. Check that it's exactly one page and under 5 MB.
- [ ] Export your résumé as a PDF under 5 MB, with AWS and AI projects near the top.

---

## Step 6. Record the video (50 minutes)

Two and a half minutes. Screen and voice. One clean take beats an edited one.

| Time | Show |
|---|---|
| 0:00 | The claim, and what the unseen years said |
| 0:25 | One decision, its five votes and its reason |
| 0:50 | The crash table: ten countries, seven crashes |
| 1:20 | The fair rival: what hiding cost, what it saved |
| 1:45 | The sealed decision, published before the market closed |
| 2:05 | What the AI got wrong and what you left out |

- [ ] Open the link in a private window before you submit it.

---

## Step 7. Test like a judge (20 minutes)

> Use **backtest-auditor**. The rules are frozen, so you may read every file in results/. First, clone our GitHub repo into a new temporary folder, follow only the README, and list each step that fails or is unclear. Then check that every number in README.md, docs/ and the report matches results/.

- [ ] Fix only what stops a judge or makes a number wrong. Push.

---

## Step 8. Submit (by 2:45 PM)

- [ ] Public repo link
- [ ] Video link that anyone can open
- [ ] One-page PDF
- [ ] Résumé PDF
- [ ] Notes: one sentence on what makes this entry different

**Decide at 2:30:**

- **If you can edit an entry later**, submit now, even with small gaps. Then improve it until 7:00 PM.
- **If the first entry is final**, submit now only if you'd be happy to be judged on this video and this page. If not, finish them and let the bonus go.

---

## Step 9. Learn the code properly (30 minutes)

In terminal 2, repeat step 3 for `evidence.py`, `metrics.py` and `data.py`. Then go through **Decoding** below.

---

## Step 10. Add today's close (10 minutes)

- [ ] After 3:50 PM: `python run.py settle`, then `python run.py report`. If Yahoo is slow, use `python run.py settle --close 123.45` with the closing price from the NSE site.
- [ ] Commit and push.

---

## Step 11. Improve without changing a rule (until 6:30 PM)

Judges see every push, so push only when the tests pass. In this order:

1. Fix whatever the judge test found.
2. Practise the five changes in **Decoding**, on a branch you throw away.
3. Ask **report-builder** for a clearer page, without changing a number.
4. If the form allows edits, record the video again with today's close in it.

Leave `config.yaml`, `factors.py`, `decide.py` and `engine.py` alone. If you find a real bug there, fix it, rerun everything, and say in the README what changed and why.

---

## Step 12. Last push (6:30 PM)

- [ ] Run `python -m pytest -q`, then commit and push.
- [ ] Open the repo, the release and the video in a private window.
- [ ] Stop. The event ends at 7:00 PM.

---

# Using subagents well

1. **Name them.** "Use the debugger subagent" or type `@` and pick one. A vague request may start a generic copy instead.
2. **Give a finish line**, such as a test file that must pass. "Make it better" never ends.
3. **Two at once, never on the same file.** Three or more is more checking than it saves today.
4. **Let them run.** They work in the background, and `/tasks` shows them. Don't edit their files meanwhile.
5. **Check the proof.** Ask for the test output, not "all tests pass".
6. **Watch the first minute.** Press `Esc` if it drifts. After two failed corrections, run `/clear` and write a better prompt.
7. **Use a second terminal to learn.** `claude --agent code-tutor` lets you talk to the tutor while the first terminal works.
8. **Watch your limits.** Each subagent uses the same allowance as you. Check `/usage`. If it's low, add `model: sonnet` to the builder files.

# Debugging

| What you see | What to do |
|---|---|
| A test fails | "Use **debugger**. Command: … Output: …" One failure at a time |
| A result looks wonderful | It's a bug. "Use **debugger**. This looks too good. Check opening prices, same-day US data and trades at the deciding price" |
| "Hold everything" is far from step 2 | "Use **data-engineer** to compare our closes with the index and list the ten worst days" |
| The same fix fails twice | `/clear`, then describe the problem fresh with what you've ruled out |
| Two agents changed the same file | `git diff`, keep one version, then rerun all tests |
| `fetch` fails | Wait five minutes and retry. Yahoo limits fast requests |
| A commit is refused | A test is failing. That's the hook doing its job |

# Decoding: understanding what was built

Ask the tutor in terminal 2:

- "Explain `run_backtest` line by line, as if I've never seen a backtest."
- "Trace one real trade from the vote to the profit, using a row in results/train_trades.csv."
- "Where could this system be seeing the future by accident? Show me why it isn't."
- "Quiz me for ten minutes like a judge."
- "Give me a small change to make. Don't help unless I ask."

**Practise these five until each takes under three minutes:** stop from 6% to 4%; switch off one factor; double the costs; raise the monthly target to 1%; add a sixth factor that always votes 0. Do them on a branch, then throw it away.

# If you're behind

| By | If this isn't done | Do this |
|---|---|---|
| 11:45 | Real data isn't in | Paste the error into the chat where you got this plan |
| 12:30 | The rules aren't frozen | Freeze now. List open findings under limits |
| 1:30 | The one page isn't written | Stop everything else and write it |
| 2:15 | There's no video | Record one take, two minutes, no editing |
| 2:45 | You haven't submitted | Use the rule in step 8 |

Cut in this order: small audit findings, page layout, video editing. **Never cut** the unseen years, the fair rival, the one page or the video.

# Building the engine with subagents instead

This takes about 100 minutes and misses the early bonus. It replaces step 1.

**First pair (60 minutes):**

> Read SPEC.md and RULES.md. Then start two subagents at the same time:
>
> 1. **data-engineer**: build btb/config.py and btb/data.py from SPEC sections 4.1 and 4.2. Finish line: tests/test_data.py passes.
> 2. **strategy-builder**: build btb/factors.py, btb/decide.py, btb/engine.py and btb/metrics.py from SPEC sections 4.3 to 4.6. Finish line: their four test files pass.
>
> Each edits only its own files. Don't touch those files yourself while they run. When both report back, run `python -m pytest -q`, show me the last ten lines, and commit each module separately.

**Second pair (40 minutes):**

> Start two subagents at the same time:
>
> 1. **evidence-builder**: build btb/evidence.py, btb/seal.py and run.py from SPEC sections 4.7 to 4.9. Finish line: tests/test_evidence.py and tests/test_seal.py pass.
> 2. **report-builder**: build btb/report.py from SPEC section 4.10, using tests/sample_results. Finish line: tests/test_report.py passes.
>
> Neither may run `python run.py final`. When both report back, run all tests, show me the last ten lines and commit.

Nothing should be skipped after the second pair.
