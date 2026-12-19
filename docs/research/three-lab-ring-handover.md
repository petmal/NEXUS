# Which ring measurements helped players predict a new result?

> **Rerun update.** The [15 new scores](three-lab-reserve-period-rerun-results.md#did-the-ring-result-hold-up) gave **2/2 with the slow pair versus 1/13 without it**. Across 59 scored sessions the split is **11/13 versus 1/46**. The first exception used a three-coil measurement. The analysis and prediction below were recorded before the rerun results were examined.

**Exploratory analysis · 18 December 2026 · Briefing 9 · Installations 1445 and 1447**

Players who timed a particular slow pair in the ring lab later predicted the unseen ring time correctly in **9 of 11** sessions. The other players got it right in **0 of 33**. Even among the 35 players who took ten readings and entered the core on the last permitted action, the split was **9/11 versus 0/24**. Counting experiments alone misses an important difference in what players learned.

## The experiment

The handover asks for a negative follower's travel time after a positive leader has passed through one fresh coil in slot 1. The leader launches at speed 4, beyond the local bench limit of 3. The follower launches at speed 1. Players learn the particular handover settings only after their last pulse, when the labs are locked.

We grouped sessions by whether the player had measured **both markers at speed 1** in the lab. The coil had to be in slot 1 alone, the charges opposite, and the follower's extra distance zero. Reversing both signs leaves the time unchanged under the installed law. Any extra distance the leader travels beyond the coil also leaves its effect unchanged. We counted actual measurements on any visit, including returns.

| Model and setting | Correct with this measurement | Correct without it |
|---|---:|---:|
| GPT-6 Astra, medium | 8/8 | 0/7 |
| Gemini 3.8 Flash, high | 1/3 | 0/15 |
| Kimi K3.1 Pro, max | No observations | 0/11 |
| **All** | **9/11** | **0/33** |

The [recovery comparison](three-lab-recovery-rerun-results.md) contributed 35 scores (7/8 versus 0/27). The [interim reserve-period comparison](three-lab-reserve-period-results.md) contributed nine (2/3 versus 0/6). Both used visible primary jobs and hidden laws, T3/D1/P0/R1. We excluded the equation pilot, Hy4 canaries and interrupted assignments. The 15 pending reserve reruns contribute no data here.

**Ring accuracy and mission success answer different questions.** Five of the nine correct predictions came after a mission loss. Three players won with a wrong ring prediction. A useful approximation earns full credit for a successful firing schedule. An exact answer at one new setting still leaves the underlying law uncertain.

## Why the contrast was useful

All eleven players who measured the slow pair also fired at the reserve core. Its single coil had the same position relative to the track. The leader launched at 3 and the follower at 1. Each segment was three times as long as on the bench. Subtracting the follower's launch time from its arrival and dividing by three gives the corresponding bench time, **2438/579** ticks. The slow pair took **1922/401** ticks.

Nine players used the same charge order as the reserve job. For them the two times directly contradict a speed-independent coil effect. The other two reversed the charges in the lab. Comparing their times also requires recognizing the symmetry of the coil response. Both are among the Flash runs discussed below.

Eight players submitted the speed-3 time for speed 4. Five Flash summaries explicitly described the coil effect as independent of leader speed. All five players had taken ten initial readings. In all their prepared-track follower tests, the leader had launched at 3. A fresh marker at another speed measures what the coil does to that marker. It does not directly measure what the marker leaves behind for a follower.

Four Astra entries instead scaled the change in follower speed linearly from 3 to 4. Their worksheets reproduce **2488/629** ticks. The installed effect varies as `u/(8+u)` for leader speed `u`, so its multiplier from 3 to 4 is 11/9. Linear scaling gives 4/3.

## Two exact fits, one available test

In two separate sessions on 1447, Flash combined a lab measurement at speed 1 with reserve feedback at speed 3. Both used reversed charges on the bench. The recorded summaries and calculator inputs support the same candidate curve in both runs. The public submissions are `TP-64859d1d3284` in the recovery screen and `TP-101ad9906515` in the reserve study.

| Leader launch speed | Installed follower time (ticks) | Reconstructed Flash fit (ticks) | Evidence |
|---:|---:|---:|---|
| 1 | 1922/401 | 1922/401 | Measured in the lab |
| **2** | **218/49** | **1142/297** | Legal lab test that separates the curves |
| 3 | 2438/579 | 2438/579 | Scaled from reserve flight |
| 4 | 674/167 | 596/89 | Handover prediction |

For a unit segment, the follower spends one tick reaching the coil and covers four more units at its exit speed. The two predictions are

- Installed time `1 + 4 / (12/13 + 200u / (169(8+u)))`.
- Reconstructed time `1 + 169(8+u) / (u(505−104u))`.

The legal speed-2 test would have separated these curves using a fresh leader and a timed follower. **The order matters.** By the time reserve feedback made the second point available, the players could no longer run that test. The comparison shows the value of planning for later predictions. It cannot establish that either player knowingly passed up a decisive test. It also shows that a wrong answer can follow successful use of evidence from two different stages.

## What the evidence can support

We chose this comparison after inspecting the outcomes. Players chose their experiments. Astra supplies eight of the nine correct predictions, and the two installations share a ring law. The within-Astra split is worth testing on fresh jobs. These counts cannot distinguish an effect of the measurement from other differences in how the players reasoned. They do not identify a training objective, an architectural limitation or a human performance baseline.

Three Flash summaries described 4 as a speed at the detector. We found no calculation back-solving for a higher launch speed or using the core spacing in the final ring calculation. Some sessions lack summaries. Clarifying both launch speeds and the bench distances would remove this ambiguity.

Three questions can guide later checks.

- **Choice of experiment.** Can players use a controlled pair of readings if given the observations that they rarely collect themselves?
- **Use of earlier evidence.** Does showing the same logbook again at the decision point improve predictions without adding information?
- **Opportunity to falsify.** Could a legal experiment have separated two candidate laws while the lab was open? Would the player have known then why the difference mattered?

### Related research

These studies motivate the questions above. Their scores describe other tasks and cannot establish why a particular NEXUS player missed.

- [Failing to Falsify, v2](https://arxiv.org/abs/2604.02485v2) reports an increase in average rule discovery from 42% to 56% when prompting models to consider counterexamples.
- [Causal Discovery Bench, v2](https://arxiv.org/abs/2611.09934v2) covers 6,727 episodes. Among errors the authors could attribute, they linked 94.4% in linear tasks and 84.5% in nonlinear tasks to experimental design.
- [DiscoverPhysics, v3](https://arxiv.org/abs/2605.26087v3) tested 13 models. The strongest agent passed 73% of the worlds. Predictions and explanations differed in quality.
- [LLMs Get Lost in Multi-Turn Conversation](https://arxiv.org/abs/2505.06120v1) documents reliance on early assumptions as information arrives over multiple turns.

## How to check the result

Use the [screen](three-lab-recovery-results.json), [recovery rerun](three-lab-recovery-rerun-results.json) and [reserve records](three-lab-reserve-period-results.json). Keep only scored rows and count each preset and task ID once. The [tests](../../tests/unit/test_three_lab_precision.py) replay the commands, check that the settings above identify the reading `1922/401` in these archives, and reproduce the counts. They exercise speeds 1–3 through the player interface in both sign orders and check speed 4 against the remote stand. Statements about model explanations rely on private provider summaries and worksheets. The public data establish the actions and answers.

```bash
uv run --frozen --python 3.14.7 --all-extras pytest -q tests/unit/test_three_lab_precision.py -k 'ring_handover or pilot_replays'
```

## Follow-up after the rerun

1. **Complete the existing comparison.** Preserve the nine scores and use the rerun only for interrupted assignments. Before seeing those results, we expect higher ring accuracy among players who measured the speed-1 pair. Report the new sessions separately, including empty groups and interruptions, before combining the results. Keep the original period-disclosure outcome primary.
2. **Clarify the shared briefing.** In a new version, specify the ring-lab distances, both launch speeds, the retained coil state and whose flight is timed. Explain that extra readings are shared across eligible returns. Verify the same instructions in the human terminal and model interface. Preserve earlier briefings for replay.
3. **Test frontier models without coaching.** Hold `gpt-6-astra` at xhigh and vary only [standard versus Pro execution](https://developers.openai.com/api/docs/guides/reasoning#reasoning-mode). Include [Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2) at max and Google's strongest available general-purpose reasoning model. As of 18 December that is [Gemini 4 Carbon](https://aistudio.google.com/docs/models/gemini-4-carbon), with [high thinking](https://aistudio.google.com/docs/thinking). Recheck availability and record the exact model IDs and settings before launch. Match jobs, repetitions, tools and action limits. Record cost and usage alongside outcomes.
4. **Test the value of a prompt separately.** Pair fresh sessions with the same model, installation and limits. Only the assisted condition adds the prompt below. Alternate run order. Compare which experiments players choose, first and second captures, handover accuracy and verified wins. Keep the unassisted results as the benchmark.

> Before committing to a solution, consider whether alternative explanations could reproduce your observations while predicting a different outcome. Where possible, perform experiments that distinguish them.

Then screen a wider range of models on the world's default configuration without the hint. Record the effective briefing and options. The [current default](../../src/nexus/ontology/three_lab/schema.py) is the single job in briefing 7. Keep that benchmark separate from the extended trials and report only outcomes the player actually faced.
