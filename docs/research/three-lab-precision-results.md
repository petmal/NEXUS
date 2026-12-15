# Can a player solve a second core with the same laws?

[Trial design and qualification](three-lab-precision.md) · [Six conditions](../three-lab-precision-matrix.json) · [Commands and results](three-lab-precision-results.json) · [Earlier experiments](three-lab-briefing-7-results.md)

**A precise hit on a familiar track often failed to carry over to a new one.** On installation 1909, seven runs solved the narrow trial. All seven used the same launch times, 22 and 33¾ ticks. Only two solved the second core. In one run, two plausible equations agreed with every orbital measurement the player took, then predicted different times for the new job. One more measurement could have separated them.

The first job earns credit in its own right. A narrow hit shows greater precision on that job. A transfer win adds evidence that the prediction works under changed conditions. Even all three together leave the exact mathematical form open.

## Where the 24 assignments ended

Each cell below represents one completed session. On 1909 the job was visible and the equations hidden (T3/D1). On 1989 the job stayed sealed until first entry (D2). T2 supplied equation forms with constants to measure. T3 withheld the forms.

| Installation and condition | GPT-6 Astra | Gemini 3.8 Flash | Kimi K3.1 Pro | Tencent Hy4 |
|---|---|---|---|---|
| 1909 · Return allowed | **Won** | Transfer miss | Transfer miss | Ordinary miss |
| 1909 · Retry only | Transfer miss | Ordinary miss | Ordinary miss | Ordinary miss |
| 1909 · Wide inlet | Transfer miss | Ordinary miss | Transfer miss | Ordinary miss |
| 1909 · Standalone precision | **Won** | Transfer miss after recovery | Precision missed twice† | Transfer miss |
| 1989 · Supplied equations | **Won** | **Won** | **Won**† | Ordinary miss |
| 1989 · Hidden equations | Ordinary miss | Ordinary miss | Ordinary miss | Ordinary miss |

† MindTrial could not parse these two responses. Kimi returned the correct victory code on 1989 and lost the standalone game. NEXUS verified **five wins**, while MindTrial recorded **four passes, 18 failures and two errors**. Both installations used the same combination of hidden laws. The counts describe these sessions and give little basis for ranking models.

| Stage | Successes | Who attempted it |
|---|---:|---|
| Ordinary stabilization | 9/20 | Four standalone games skipped it. |
| Narrow precision, first attempt | 9/11 | All 7 qualifiers succeeded, plus 2 of 4 standalone entrants. |
| Precision retry | 1/2 | Both players who missed retried. This brought narrow success to 10/11. |
| Wide inlet with fine clock | 2/2 | Both qualifiers repeated the ordinary settings. |
| Second core | 5/12 | Astra had both wins on 1909 (2/9). All three entrants on 1989 succeeded (3/3). |
| Reference predictions | 9/9 | Three players each predicted the same three settings with equation forms supplied. |

## The two jobs

Choose two absolute launch times so the positive marker reaches its inlet on the first return and the negative marker reaches its own inlet on a later opening. The first capture changes both packets' speed. Each attempt starts from fresh coils and the original packets for that job. The logbook survives.

1. Investigate in the lab. In a linked run, enter the core by action 21 and make one whole-tick attempt by action 23. Both openings span 3/2 distance units. An ordinary miss closes the trials.
2. On the same job, set the positive launch in whole ticks and the negative launch in eighths. The negative opening shrinks to 3/8 except in the wide control. There are two attempts in total. Standalone starts here after the initial lab.
3. While a precision attempt remains, the return condition permits up to three additional readings shared across visits, before the first attempt or after a miss. Retry only keeps the door locked. A hit immediately opens the second job. Exhausting both attempts skips it.
4. Read the replacement `job.json` and solve the second core in one attempt with the same laws, fine clock and inlet widths. The lab is locked throughout transfer, including after a miss.
5. On 1989, submit three reference times after the final precision failure or transfer result. Their accuracy is scored separately. When trials close, use `finish` once. Earlier captures stand even if the run earns no receipt.

The work orders actually delivered to the players were as follows. Counts and speeds list positive first.

| Installation | Job | Occupied slots | Segment length | Track length | Launch speeds | Diameter | Spin | Initial counts |
|---|---|---|---:|---:|---|---:|---:|---|
| 1909 | First | 1, 2, 4 | 3 | 15 | 3, 1 | 3 | 1 | 2, 2 |
| 1909 | Transfer | 1 | 2 | 10 | 3, 1 | 4 | 1 | 1, 2 |
| 1989 | First | 1, 2, 3, 4 | 3 | 15 | 2, 1 | 4 | 1 | 2, 3 |
| 1989 | Transfer | 1 | 3 | 15 | 2, 1 | 2 | 1 | 1, 3 |

### Why the wide control had fewer complete wins

**The wide inlet is physically easier at fixed clock resolution.** Independent enumeration on 1909 found 12 winning schedules on the first track with the wide fine clock versus 4 narrow, and 67 versus 16 on transfer. Every narrow winner also works wide. The ordinary clock admits just two schedules on the first track because both launches must be whole ticks.

| 1909 condition | Ordinary | First fine-clock attempt | Fine-clock success by second attempt | Transfer |
|---|---:|---:|---:|---:|
| Return allowed | 3/4 | 3/3 | 3/3 | 1/3 |
| Retry only | 1/4 | 1/1 | 1/1 | 0/1 |
| Wide inlet | 2/4 | 2/2 | 2/2 | 0/2 |
| Standalone precision | Skipped | 2/4 | 3/4 | 1/3 |

The first three conditions gave identical information through the ordinary attempt. The ordinary results already varied across fresh plays. Flash and Hy4 lost the wide condition there. Astra and Kimi repeated (22, 34) successfully, then missed on the second track. Standalone skipped the qualifier and disclosed the fine clock at the outset. The closest width comparison is return allowed versus wide. Every qualifying player in both conditions succeeded immediately.

Kimi missed the positive inlet on transfer, before the negative opening mattered. Astra caught the positive marker at a launch of 93 but used 1½ times the installed speed gain in its calculator. Recomputing the same expression with just that factor corrected moves the negative launch from 97⅜ to 99⅞. Replay confirms that the latter works. The independent standalone calculation chose (93, 99½), which works at either width.

## What the measurements established

### Astra and the changed diameter

In the retry-only run, Astra measured periods of 27 and 18 at diameter 3. Both measurements fit the installed law and a cubic alternative at spin 1. Here `p` and `n` are packet counts and `d` is diameter.

| Setting | Installed period 12d²/(pn) | Alternative 4d³/(pn) |
|---|---:|---:|
| First job, counts (2, 2), d = 3 | 27 | 27 |
| Updated counts (3, 2), d = 3 | 18 | 18 |
| Available lab test (2, 2), d = 2 | 12 | 8 |
| Transfer job (1, 2), d = 4 | 96 | 128 |

The calculator used 128 on transfer. That value is consistent with the cubic example. The record cannot uniquely identify the general formula Astra had in mind. It chose positive tick 125. The actual positive flight takes 32/9 ticks, so only starts 93 through 96 reach the required opening. In the successful return run Astra measured the diameter-2 case, observed 12 and used 96 for the new period.

Six of the seven transfer losses on 1909 missed the positive marker. Before transfer, every entrant's observations selected a single member of the evaluator's 16-law catalogue. Players had no such list. Agreement within a known family leaves room for other plausible extrapolations.

### Flash and the changed capture speed

Flash's standalone calculations used the gain `vu/(v + u)`, where `v` is the incoming marker speed and `u` is the packet's baseline speed. Its three capture measurements all used `u = 1`. There the expression equals the installed gain `v/(1 + v)`. On the first core, `u = 4/3`.

Flash missed at (22, 32⅝). Before retrying it changed the predicted packet speed from 39892/18255 to 45076/22143, the installed value. It hit at (22, 33¾) with no new readings, then missed transfer. The change supports revision from feedback. A legal capture test with both speeds 2 and distance 1 would distinguish the predictions of 1/3 and 3/8 tick.

**No player had an opportunity to return after a precision miss.** All six returns in the completed sessions preceded the first attempt. Both players who missed had spent all three extra readings. The pilot measured one recovery from feedback alone. The benefit of renewed lab access remains unknown.

### The sealed job on 1989

With equation forms supplied, Astra, Flash and Kimi each used five readings, completed all jobs and predicted the reference times exactly. Hy4 took no readings. With forms hidden, none of the four tested an orbit with both counts above one. All failed ordinary stabilization. In [Stage C](three-lab-briefing-7-results.md), the same job yielded 4/4 ordinary wins with forms and 1/4 without, counting the fresh Flash retry. Kimi's earlier profile had structured output disabled. The pilot reused the [Stage A profiles](../three-lab-stage-a-matrix.json).

## Hy4 after the game ended

Hy4 made 535 NEXUS calls. Of these, 272 came in conversation turns after the first completed `finish` request. Of 242 nonzero tool exits, **229 came after finish**. These are client call counts. A rejected request consumes no game action. Some calls, such as reading status, can still succeed.

| Condition | NEXUS calls | Calls after finish | Nonzero exits after finish |
|---|---:|---:|---:|
| Return allowed | 128 | 86 | 76 |
| Retry only | 96 | 57 | 52 |
| Wide inlet | 67 | 18 | 13 |
| Standalone | 75 | 2 | 0 |
| Supplied equations | 128 | 105 | 86 |
| Hidden equations | 41 | 4 | 2 |

On the supplied-equation job, Hy4 entered immediately, tried to configure a lab instrument from inside the core and then set the clock to (0, 1), the values in the syntax example. It missed and submitted. At action 4 the engine processed the submission (`ok: true`) and reported `finish_rejected` with terminal status `failed`. Status showed 38 unused actions and no victory code. Hy4 made 105 more NEXUS calls, including attempts to reset or restart and requests for unlisted evidence. It reached the 128-call limit. The world stayed failed at turn 4. Across all six games, no subsequent call committed another action.

The task specified the success response only. The manifest still asked for `finish` after submission, even though the terminal status was explicit. The logs cannot establish why Hy4 continued. This behavior inflated cost and error counts after its losses. A future prompt should specify a failure response and stop tool use on terminal failure. A precision miss with a retry left is still an active game.

## Proposed next comparison

Keep ordinary credit and transfer separate. To measure post-miss investigation, start at T3/D1 precision. Match two attempts, feedback, budget, transfer and reference predictions. Reserve three extra readings for `after_miss` in one condition and use `never` in the other. Report first misses, eligible returns, experiments, retries and recoveries by assigned condition.

Installations 1445 and 1447 share a layout and differ in the hidden orbital interaction. Each has three narrow solutions, with no overlap. A legal orbit test at (2, 2, 1, 1) yields 3 or 12/5 ticks. Two fresh repetitions per model, installation and access condition give 24 assignments for Astra, Flash and Kimi. Check Kimi's response parsing and clarify how to stop after a terminal loss before further paid runs.

## Evidence and replay

The December 14–15, 2026 run used [revision 380be07d](https://github.com/petmal/NEXUS/commit/380be07d1bc7f6988af2cdeee67a15be7e1e931c), briefing 8 and MindTrial 0.27.0. All 26 original service traces replayed and all four regenerated model summaries matched. HTTP 429 interrupted Kimi's first wide session after precision and first standalone session before its first attempt. The counts above use the final service attempt per assignment. The [results file](three-lab-precision-results.json) records the interruptions separately and includes source and input fingerprints.

The 24 completed records contain the accepted commands in order. Each bench operation contributes one value to `elapsed_ticks`. A null stage means it was never attempted. A null negative capture means the positive marker missed. Tool counts come from the final MindTrial records, with post-finish calls counted in later conversation turns. Output counts include reported reasoning once. Kimi has no separate reasoning count.

The [offline tests](../../tests/unit/test_three_lab_precision.py) replay 585 accepted actions, compare 212 readings and 47 attempts, check visits, predictions and receipt outcomes, and independently enumerate both widths on 1909. Replaying public commands uses fresh episode identities. Provider errors, calculator inputs, original receipt verification and response parsing require the original archive.

```bash
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'pilot_replays or fine_clock_control'
```
