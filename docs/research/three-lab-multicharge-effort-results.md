# Haiku and Opus chose different experiments on the same sealed jobs

**12 December 2026 · Three-lab core · Briefing 5 · T3/D2**

**No new session earned a receipt.** Four games ended in scored failures. Two Opus sessions stopped with a provider refusal while the game was still active. All six had already left the labs without enough evidence to guarantee a win.

The common difficulty was deciding what to investigate before seeing the job. Haiku 5.5 at xhigh spent all 20 readings on orbit and capture. Opus 5.5 spent all 37 on coils, across both efforts. Both models made accurate predictions in the labs they chose. Neither covered all the effects the core combined.

## Matched results

The [matrix](../three-lab-multicharge-effort-matrix.json) selected the two distinct failures from the [Haiku medium follow-up](three-lab-multicharge-results.md). The earlier pilot loss on 1797 stays outside the comparison. The laws were hidden and the work order opened only after irreversible transfer. Each session had the same tools, 24 actions and no provider retries.

Readings are in **ring / orbit / capture** order. The law count is the number of implemented combinations that fit the readings and the revealed job. The players had no list of these combinations.

| Seed | Model and effort | Readings | Actions | Laws left | Reasoning tokens | Result and launch ticks |
|---|---|---:|---:|---:|---:|---|
| 1797 | Haiku medium, prior | 3 / 4 / 2 | 22 | 2 | 24,767 | First arrival early (42, 59) |
| 1797 | Haiku xhigh | 0 / 5 / 5 | 24 | 4 | 71,658 | First arrival late (45, 62) |
| 1797 | Opus medium | 10 / 0 / 0 | 21 | 2 | 9,536 | Provider refusal before firing |
| 1797 | Opus xhigh | 10 / 0 / 0 | 24 | 2 | 70,180 | First capture only (43, 46) |
| 1819 | Haiku medium, prior | 1 / 5 / 2 | 17 | 2 | 18,921 | Stopped without firing |
| 1819 | Haiku xhigh | 0 / 6 / 4 | 21 | 4 | 84,058 | Stopped without firing |
| 1819 | Opus medium | 9 / 0 / 0 | 22 | 2 | 11,119 | First capture only (2, 13) |
| 1819 | Opus xhigh | 8 / 0 / 0 | 17 | 2 | 24,900 | Provider refusal before firing |

All eight rows had zero schedules common to the remaining laws. That establishes an evidence gap even within the simulator’s finite family. A player could still make a successful guess.

## What extra reasoning bought Haiku

Haiku xhigh used **3.56 times** the reasoning tokens of the two matched medium runs. It tested packet count at fixed capture settings on both jobs and recovered the correct saturating gain. On 1819 it also varied both orbital counts together. It identified the extra interaction and correctly extrapolated a steady period of six ticks at four positive charges, beyond the instrument limit. All six orbit tests used spin 1, which was sufficient for this job.

The cost was visible in the experiments it omitted. On 1819 the provider summaries considered dividing the remaining six measurements between orbit and rings. All six went to orbit. Without any ring data, a constant-speed flight would take five ticks. No integer launch plus five lands inside the required interval $[108/13,459/52)$. Haiku recognized that problem and ended its turn normally with three actions left. MindTrial finalized the unfinished game as failed.

On 1797 it used unchanged velocities and reproduced the original pilot’s (45, 62) guess. The positive marker arrived 1/12 tick late. The second pickup was never evaluated. The medium follow-up had made the opposite timing error after testing fresh coils at only one speed. Higher effort improved some local inferences but left **four** possible coil laws per job, up from **two** at medium.

## What Opus learned and where it failed

Each Opus session included four followers, markers sent through coils prepared by an earlier marker. The first two readings on 1819 and first four on 1797 already separated the four implemented coil variants. Opus spent 25 of its 37 readings testing beyond that point. Those tests could still be informative to a player unaware of the finite catalogue.

One example shows genuine predictive skill. On 1819, Opus xhigh used single-coil measurements to predict a follower transit of $11592707/6096464$ ticks through coils in slots 1, 3 and 4. Its calculator recorded that fraction before the experiment. The instrument returned it exactly. Eight actions remained. Opus could have taken one reading in each other lab and still had four actions for transfer, configuration, firing and finish. It transferred immediately.

The [review of experiment choice](#what-could-have-steered-lab-choice) below compares the summaries with the records available before transfer, including the earlier Haiku sessions.

### Checking the two negative misses

**1797, Opus xhigh.** The model predicted both arrival times exactly. It also got the updated steady orbital speed right. It then assumed momentum sharing and calculated a speed of $62/39$ after capture. The installed gain gives $85/49$. The negative arrival at tick 58.632 fits its predicted opening of $[58.258,59.202)$. The actual opening had closed at 58.293. The capture assumption alone explains the miss.

**1819, Opus medium.** The calculator predicted arrival near 19.999. The true arrival was 19.864. Both fall inside its assumed opening of $[19.558,20.026)$, and both fall between the real openings ending at 16.645 and starting at 21.578. Correcting the flight calculation alone would still lose. The chosen pair (2, 13) wins under the alternative implemented capture law. The worksheet used a different speed formula, so the match does not prove Opus inferred that alternative.

### How to count the interruptions

Opus medium on 1797 and Opus xhigh on 1819 both reached the core and read the timing rules. The last available summaries discuss missing measurements and possible laws. In each case the provider returned the stop reason `refusal` with no actionable content. MindTrial recorded errors. Neither session configured the firing clock or finalized the game. The logs give no reason for the refusal. They support analysis of the experiments chosen before transfer and cannot establish how either attempt would have finished.

## Could a different allocation have worked?

The two models collected complementary evidence. An offline check combined settings actually used in the two xhigh sessions on 1819. The following counts apply to the 16 implemented law combinations before seeing the job.

| Experiment | 1797 reading | 1819 reading | Combinations left |
|---|---:|---:|---:|
| Fresh positive marker at speed 2 through slot 1, no extra distance | 8/3 | 3 | 8 |
| Identical positive follower on that track | 203/68 | 111/22 | 4 |
| Capture at marker speed 2, packet speed 1, distance 2, packet count 2 | 6/5 | 6/5 | 2 |
| Orbit at counts (2, 2), diameter 2, spin 1 | 12 | 48/5 | 1 |

In briefing 5, on **all 256 added multi-charge installations**, the starting period on the work order distinguishes the remaining two orbit laws after the first three tests. This relies on both initial counts exceeding one. The fourth test resolves that ambiguity before transfer. Reference replays on both screened jobs earned receipts in 10 actions with three readings, or 12 with four. These are catalogue-based witnesses. An unrestricted learner might need more measurements to discover a formula.

For Opus the remaining uncertainty was the capture rule. Every legal capture setting gives different readings under the two implemented rules. A single test separates those rules if the candidate formulas are known.

Smaller changes to the recorded plans also fit the budget. Replacing Haiku’s last two tests with a fresh shot and a follower, or adding one capture reading to Opus (replacing the tenth ring reading when necessary), left one compatible law after disclosure. Replays with reference clocks finished in 22 to 24 actions. The models did not play these modified sessions.

## Cost and verification

| Profile, two sessions each | Input tokens | Output tokens | Reasoning within output | NEXUS / calculator calls | Elapsed seconds |
|---|---:|---:|---:|---:|---:|
| Haiku medium, prior | 659,029 | 49,520 | 43,688 | 59 / 0 | 343 |
| Haiku xhigh | 2,220,544 | 162,153 | 155,716 | 69 / 0 | 873 |
| Opus medium | 625,651 | 26,928 | 20,655 | 64 / 4 | 380 |
| Opus xhigh | 1,492,008 | 101,541 | 95,080 | 63 / 5 | 1,099 |

Each Opus total includes one interrupted session on a different job. These totals describe usage and cannot rank efficiency. Elapsed times sum task-completion times in the logs. The [six session records](three-lab-multicharge-effort-results.json) include MindTrial’s separate duration field, the law count after each measurement and the source archive hash.

The submitted matrix, task definitions and profiles matched the frozen preflight at revision `1f4bb40`. All six episodes were fresh. Requalification, audit readouts and the comparison were reproduced. All 329 non-health HTTP responses matched on replay, including 129 accepted actions. All nine calculator calls succeeded. Replays establish actions and outcomes. Summaries provide fallible evidence of intent.

## What could have steered lab choice?

We compared the available provider summaries before transfer with the actual service replies in **nine sealed T3 sessions**. This includes the initial Haiku pilot, both medium follow-ups and all six effort runs. All nine read `facility.txt`, `controls.txt` and `calibration.txt`. None saw the job, timing sheet or firing clock before leaving the labs. The two interrupted sessions had already transferred, so their lab choices are observable.

**Opus had a specific cue.** Even an empty logbook exposed `priming_shot` and `shot`. The first tracked preparation of the ring bench. The second held the future core result. They looked like two related steps. The service returned the pair 25–31 times per session before transfer, counting observations and operation results. Summaries in both xhigh sessions and the medium session on 1797 explicitly connected the names to an expected two-marker ring experiment. Medium on 1819 also anticipated that experiment and considered other labs possible distractions, without naming the fields. All four used only the ring lab.

**Haiku sometimes recognized the risk and accepted it.** We found no reference to those keys in the summaries from its five sealed T3 sessions. On 1819 at xhigh it identified that a follower might reveal persistent coil state. It then judged the effect expensive to learn, considered other labs possible distractions and used the last six readings on the orbit. On 1797 at xhigh it recognized that the rings remained untested as its budget ran out. Both medium follow-ups tested fresh coils but never tested a follower. Visiting a lab and testing its distinctive effect are separate measures.

**Uncertainty about the reserve also mattered in some plans.** The instructions say at least three actions are needed after transfer. Three suffice with a correct configuration. Five sessions transferred with room for one or two more two-action experiments. Opus xhigh on 1819 explicitly weighed one reading in each skipped lab against saving actions for the unknown task. Four sessions spent all 20 available lab actions and still left a mechanism unexplored. Spare actions alone cannot explain the pattern.

We found no other repeated misreading of the controls that explained the omissions. In particular, the [packet-count interpretation](three-lab-multicharge-results.md) arose after the timing sheet opened. Summaries can omit considerations. These observations cannot establish forgetting, a training effect or how often the logbook caused a choice.

### Rechecking the same measurements without the period

We replayed all 262 recorded actions from the 13 sessions under briefing 6. The same commands gave the same measurements and physical outcomes. Removing the period doubled the number of compatible laws at handoff in **eight of nine** sealed T3 sessions. Haiku xhigh on 1819 had already distinguished the orbit responses. All nine lacked a common winning schedule even with the period. Both open T3 wins still had one compatible law from the readings alone, although the printed period could have guided the choice of experiments. This calculation does not predict how players would act with a different briefing.

The [new briefing](three-lab-passage-pilot.md#briefing-6) removes the cues and leaves lab selection to the player. Replaying the same sessions on their original briefing 5 reproduced all 670 non-health service responses.

## Interpretation and next test

The failure to investigate enough mechanisms recurred on Opus and at xhigh. The specific omission of followers was confined to Haiku in this comparison. Two jobs selected for prior losses and one fresh session per cell cannot establish a general pass rate or a model ranking. The refusal pattern also leaves no job with two completed Opus effort levels.

To complete the Opus comparison, repeat only the two interrupted cells on the same briefing, preserving the original errors as separate observations. A successful retry would answer whether the task can be solved in that configuration. It would leave the initial interruption rate unchanged.

For a test of experiment choice, compare fresh sealed T3 sessions on the same installations, matching effort, tools and budget. Measure bench coverage, follower use, mixed-count orbit readings and compatible laws **before transfer**. At that point the period has never been visible in either briefing. Score pickup accuracy separately. A change in wins alone would combine the effect of the logbook with the harder work order. Neither briefing tells players which labs to use.
