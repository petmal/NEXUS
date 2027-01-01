# How to check the December three-lab study

[Scientific report](three-lab-benchmark-results.md) · [Tables](three-lab-benchmark-tables.md) · [Study rows](three-lab-benchmark-games.jsonl) · [Analysis code](../../scripts/analyze_three_lab_benchmark.py) · [Operator guide](../three-lab-benchmark.md)

## Scope and provenance

We used only the final cumulative export of the 30–31 December 2026 run. Pair, stage and partial ZIPs overlap it. Earlier studies supply external comparisons and a set of candidate equations. No historical scores enter the new totals.

| Item | Value |
|---|---|
| Export | `NEXUS_three-lab_20261230T043504Z-2917c77f_FINAL_160of160_r967_ANALYSIS.zip` |
| ZIP SHA-256 | `98ba7914bde9da26faf0a87f853744a2394a0f36926dd037aaa240e30e02da45` |
| Final runner revision | `ebdf799de6c715eab3831500e95b919a1645f6c1` |
| Pinned service image ID | `sha256:0db4ebda593aa1f1eaa432daec2770a47f6a586483da54840391e71959ab3ba3` |
| MindTrial | v0.27.1, evaluation seed 42 |
| Design | [Versioned matrix](../NEXUS-three-lab-matrix-v1.json), with the [documented operational updates](../three-lab-benchmark.md#correct-glm-routing-after-a-completed-opening) |
| Final matrix digest in the manifest | `b2da8cc857b8e3052cb84d5b333b19330972de7387b2a59a0bcdec53df9ad841` |

The final runner revision identifies the export. Earlier starts used earlier revisions of the supervisor. They kept the same service image. The schedule, model choices and unassisted conditions predate the analysis. The splits by measurement choice, individual trace explanations, candidate fits and sensitivity checks are exploratory. We chose examples for explanatory value after inspecting the data.

### Conditions

All benchmark games used `three-lab-passage-v1`, axis version 2, briefing 10, T3/D1/P0/R1. The primary work order was visible and the equations and reserve period hidden. The player had 42 accepted actions, 20 before first entry, with entry due by action 21. A first miss allowed up to three shared return readings. The second primary pulse was the last. A successful primary closed the lab and opened one reserve pulse. The service, secret and history were fresh for every start. The harness allowed 224 model turns, 128 NEXUS calls and 96 calculator calls. A game action, a tool call and a model turn are different units.

There were 18 requested model IDs and 19 presets. These are the deployed request labels and effort settings from the final matrix. Provider effort scales have no common numerical interpretation.

| Provider | Preset, requested ID and effort |
|---|---|
| OpenAI | astra and medium = `gpt-6.3-astra` xhigh and medium, sol = `gpt-6.2-sol` xhigh, luna = `gpt-6-luna` medium |
| Anthropic | opus = `claude-opus-5-6` xhigh, sonnet = `claude-sonnet-5-6` xhigh, haiku = `claude-haiku-5-5` medium |
| Google | carbon = `gemini-4-carbon`, neon = `gemini-4-neon`, helium = `gemini-helium`, all high |
| DeepSeek | ds = `deepseek-flash` max, pro = `deepseek-v4-pro` max |
| Moonshot | kimi = `kimi-k3.1-pro` max |
| Alibaba | qwen = `qwen4-max` xhigh |
| OpenRouter | hy = `tencent/hy4` high, wonder = `meta/muse-wonder` max, glm = `z-ai/glm-5.4` max |
| xAI | grok = `grok-4.7` xhigh |
| Mistral | mistral = `mistral-5-flash` high |

The matrix varies structured response settings, tool adapters, token ceilings and streaming by model. In particular Kimi, DeepSeek Pro and all three OpenRouter presets disabled structured output. Qwen used text transport with structured answers. DeepSeek Flash and Mistral also used structured output. A named endpoint can change behind an alias. We compare these systems as operated. Wall times include tool and service delays. The tables use reported output under each adapter's convention, including reasoning where reported in that total. Do not infer equivalent computation or billed cost from these fields.

### Unit of analysis

- A scheduled game is a slot. Choose its selected attempt, or retain its last trace for audit if unscored. Never choose an attempt by its success or treat retries as repetitions. Each scored win in this run has a matching physical win and accepted receipt. Physical failures with an invalid or missing final answer remain unscored.
- The standard stages were 1445/1447 run 1, 936/938 run 1, 936/938 run 2, 1445/1447 run 2. Within each pair the order varied by preset and reversed on repetition. Holds allowed global stages to overlap. Stage number does not measure elapsed experience.
- Pair by preset and standard stage to compare installations. Pair by preset and seed to compare repetitions. Require both scores, then require both to reach the relevant step for conditional contrasts. There are 67 complete standard installation pairs out of 76 and 68 complete repeat cells out of 76. They reuse the same observations. The four additional complete challenge pairs bring the operational total to 71.
- Stage 5 gave four selected presets one A then B pair each. Earlier orbit trials reversed order in a second repetition. The new fixed order cannot identify an order effect. The A physics overlaps 1447. The four challenge presets alone won 3/8 in the two standard 1447 runs and 3/4 in fresh A games. Keep their A games separate even though the physics agrees.

## Audit of incomplete and replaced games

There were **166 starts**. Alongside 160 retained games were one successful live F05 control, three interrupted starts and two superseded GLM games. The control is outside every scientific table. The final export records 166 distinct service and trace identifiers and 166 replays. The host operator's final verification reported zero outstanding attempts.

- A Kimi interruption on 1447 run 1 and a DeepSeek Pro timeout on 1445 run 1 were followed by scored losses. DeepSeek Pro on 938 run 1 timed out, then ended without a score. Recovery used fresh sessions. The operator extended the DeepSeek request timeout during the study. The transport change matters for completion and timing.
- A tool diagnostic reproduced missing filenames on the original GLM route. Both GLM opening losses were replaced under the restricted Reka/Modal routing policy, with Reka first. All eight retained GLM slots used the revised condition. The replacement opening games also lost. The route decision followed inspection of the first pair. The old games remain part of the operational record.
- The archive's `initial_score` column has 52 wins and 97 losses in 149 scores under the applicable conditions. The final selection added two scored losses. No additional win came from retrying a game. The first valid GLM condition already refers to the new route.

| Unscored assignments | Count | State at interruption | Evidence |
|---|---:|---|---|
| DeepSeek Flash 1445 run 1 and 938 run 2, Qwen 938 run 2, Mistral 1447 run 2 | 4 | Failed reserve | Final response or decoding error after the physical result |
| Mistral 1445 run 1 and 936 runs 1 and 2 | 3 | Failed reserve | Turn limit, respectively 51, 73 and 75 later tool calls |
| DeepSeek Pro 938 run 1 and Muse Wonder 938 run 1 | 2 | Active | Length stop with no actionable response |

The compact export records world, call counts, error class and stop reasons. Four other games ended at the initial entry deadline and five submitted a negative answer without a terminal tool event. Those nine are scored losses with missing handovers. More specific error descriptions also draw on the operator's MindTrial diagnostics. The nine gaps are concentrated in five configurations. Mistral has only four scores. Later calls after failure merit a separate terminal-handling test. HY4's [earlier long post-game loop](three-lab-precision-results.md#hy4-after-the-game-ended) did not recur in its eight games.

Seven unscored games had already missed the first reserve marker at one diameter. Adding them **only to a physical sensitivity check** gives 50/58 versus 0/65 first catches. The two active games have no final physical outcome. There is no indication of an omitted physical win, duplicate score, incorrect shot verdict or need to replace an accepted result. To measure completion under a different harness, start a separately labeled comparison.

## Which laws differ?

Let p and n be the two charge counts, d diameter and s spin. [The engine](../../src/nexus/ontology/three_lab/physics.py) uses these steady periods.

| Installation | Period T |
|---|---|
| 1445 and 936 | 12d² / (s p n) |
| 1447 and 938, also challenge A | 12d² / [s (pn + (p−1)(n−1))] |
| Challenge B only | 2d² ((p+n)² + 2) / [s (pn)²] |

The interaction vanishes when either count is one. Measurements with both counts above one separate the standard mates. Challenge A and B instead differ at accessible count pairs (1,2), (2,1), (2,2) and (3,3). An archived distinguishing flag therefore has a **different comparator** across the two experiments. The earlier Astra-medium alternative is a third comparison. We used the [historical equations](three-lab-orbit-pair-results.md#checking-every-miss) unchanged on 1447 and the challenge only.

| Installation | Primary positive ticks | Full primary schedules | Reserve period before capture | Reserve positive ticks | Full reserve schedules |
|---|---|---:|---:|---|---:|
| 1445 | 29 | 3 | 27 | 22, 23 | 7 |
| 1447 and A | 29 | 3 | 27 | 22, 23 | 8 |
| 936 | 10, 11 | 10 | 48 | 42, 43 | 6 |
| 938 | 10, 11 | 10 | 192/5 | 32, 33 | 5 |
| B | 29 | 3 | 99/4 | 20 | 4 |

A clock `P N U` means absolute launches at P and N + U/8. We used [the exact schedule grid](../../src/nexus/ontology/three_lab/precision.py), including the 1–32 tick delay and half-open inlets. The standard mates have disjoint full winning schedules at both steps. The challenge mates share all primary responses and have disjoint reserve schedules. None of the failed pulses in the retained traces would succeed in full on the other member of its own pair.

### Testing alternative explanations

Recompute the path at the observed gap. Write C for the circumference, a for the positive arrival time and b for the negative arrival time. For a replacement period T, compute offset (a−T)C/T. The first catch requires an offset in [0, 3/2). At capture the positive count increases by one. Use C divided by the updated period plus the installed pickup speed increment. Advance for b−a and check the opposite inlet of width 3/8 on each passage. Only period changes. For the eight-rule check, first discard each rule contradicted by any measured orbit period. We never used the handover to choose survivors.

For Kimi on 936 run 1, replacing T by T × 2/d gives first offset 5/6 and post-capture speed 32/16 + 48/25 = 98/25. On the second passage the negative offset is 138983/521700, inside [0, 3/8). The linear alternative's allowable positive ticks are 31 and 32 on 1445/1447, 18 on 936 and 13 on 938. Each set is disjoint from the installed ticks. A clock compatible with a surviving rival is a witness to ambiguity. It gives no unique account of the reasoning that produced it.

For the ring comparison we required a measured follower, a fresh first coil in slot 1 only, both speeds one, opposite signs in either order and zero additional follower distance. We used every visit. The handover target is 674/167 on 1445/1447 and 39/14 on 936/938. We checked the two layouts separately. Forecast accuracy always uses submissions as its denominator.

### A separate capture check

After seeing two identical Astra medium failures, we looked at the speed gain used in calculator calls. On 1447 the speed of the incoming marker is v = 5184/2197 and the new steady speed before the gain is 8/3. Sol's calculator at model turn 21, Astra medium at turns 46 and 37–38 in its two runs, and Astra xhigh on challenge B at turn 62 evaluated the equivalent of 8/3 + v/3. Those are tool turns in the archive, distinct from accepted action numbers. For comparison, the installed speed adds v/(1+v).

An analyst can extend v/3 at the primary count p = 1 to v/(p+2). This extension agrees exactly with the installed gain whenever v = p+1. We checked **all** scored 1445, 1447, A and B games with one or more capture readings for compatibility, then repeated each primary shot at the same time under this single change. The [six surviving games](three-lab-benchmark-tables.md#an-alternative-capture-gain) include five successful second clocks under the alternative. A matching alternative does not certify that a particular expression was used to select a clock. Model-supplied expressions were inspected as text, never executed. The numerical checks use the public measurements and clocks. The original calculator entries remain in the operator archive.

## Robustness and uncertainty

- Wins on the simpler orbit were 30/72 scored with four missing. On the interacting orbit they were 17/71 with five missing. Even assigning all missing slots in favor of the latter leaves 30 versus 22 wins in 76 slots each. Reversing the extreme gives 34 versus 17. These deliberately loose bounds include the seven known physical losses. Within 936/938 alone the missing-score bounds can touch. Installation 1447 remains lowest under every assignment of its gap.
- Fourteen presets supplied all eight scores. Keeping just them leaves 15, 5, 15 and 11 wins out of 28 per installation in report order. Of 18 presets with at least one complete installation pair, seven had more exclusive wins on the simpler side, one on the interacting side, ten tied. Mistral had no complete installation pair. Dropping any single preset leaves a net advantage of 9–14 wins among complete comparisons.
- The 14 versus 1 exclusive wins split 7 versus 1 when the simpler installation ran first and 7 versus 0 when it ran second. They split 8 versus 1 in the first repetition and 6 versus 0 in the second. Grouping by scheduled position alone gives 7 first-only and 8 second-only. Raw repetition rates are 25/71 and 22/72, or 25/68 and 22/68 in complete repeats.
- The four installations come from two layouts. Configurations share model families, providers and jobs. Multiple observations from a preset are dependent, and multiple comparisons share the same games. These are exact descriptions of a selected panel. An independent-games significance test would overstate the amount of independent evidence. Two repetitions are inadequate for precise per-model probabilities. Conditioning on a reserve shot or handover can also select different players.

## Reproduction

From the repository root in a synced development environment, run the following. Neither command starts a model or a service.

```bash
uv run --frozen --all-extras python scripts/analyze_three_lab_benchmark.py
uv run --frozen --all-extras pytest -q tests/unit/test_three_lab_orbit_pair.py
```

The first command reads the public JSON Lines file, checks physical results, recomputes the contrasts and compares the generated Markdown tables and SVG byte for byte. To check the original ZIP as well, set `archive` to its local path and run the following.

```bash
uv run --frozen --all-extras python scripts/analyze_three_lab_benchmark.py --archive "$archive"
```

The optional mode verifies the ZIP digest, CRCs and listed hashes, checks slot order and attempt joins, compares the shot telemetry and the distinguishing flags, and confirms the public projection matches the ZIP. Add `--write` only to regenerate derived files. Keep assertions enabled. The test cross-checks all eight candidate equations against the earlier test implementation over the 72 bench settings.

### Public data dictionary

Each line represents one assignment, with the selected trace or last trace when unscored. Order follows the schedule.

| Keys | Interpretation |
|---|---|
| `slot`, `preset`, `seed`, `repeat`, `stage`, `position`, `attempt` | Game key, setting, installation and schedule indices, retained start number. Seeds 1 and 2 are the separate challenge. |
| `score`, `world` | 1 accepted win, 0 scored loss, null unscored. The audited world state is separate. The last tool call can still show an active session when a player submits a negative answer early. |
| `readings` | Arrays of accepted action number, visit (0 initial, 1 return), instrument, setting, prior preparation and exact value. [Instrument interpretation](../../src/nexus/ontology/three_lab/installation.py) includes the ring leader. |
| `shots` | Action number, stage (precision or transfer), clock triplet, first catch, complete pulse success. |
| `handover` | Numerator and denominator for ring, orbit and capture in order, or null if absent. |
| `calculator`, `nexus`, `after_terminal`, `actions`, `seconds`, `output` | Recorded tool counts, later tool calls if applicable, accepted actions, elapsed time rounded to milliseconds and reported output tokens for the retained start. |

We checked **1,753 lab measurements, 373 shots and 447 individual predictions** from 149 handovers, including retained traces from unscored slots. Recomputed shot results agree with exact schedule membership. A separate reconstruction of the archive joins, paired outcomes and physical quantities gave the same results. Recomputing in an environment with the same laws shares assumptions with the verifier.

Raw transcripts, calculator text, secrets, receipts, account records, service IDs and payment details are excluded. The export marks public capture complete and semantic verification of public responses false. These checks cannot certify every line a model actually saw, recover an unreported internal model revision or replace an original-secret replay. The game data expose solutions to these fixed tasks. Future blind generalization tests should use fresh apparatus and previously unpublished law combinations.

## Before making stronger claims

1. **Effect of diameter exploration.** Randomize an additional reading at a second diameter against a matched reading at the primary diameter. Hold count, spin, number of orbit observations, total actions, primary evidence and feedback policy fixed. Include fresh layouts where the two diameter rules require different first launches. Prespecify first reserve catch per assignment and report access to reserve separately.
2. **Capture ambiguity.** On an otherwise matched task, vary incoming speed while holding count fixed. Ask for a predicted time at an unused speed before the shot. This would separate a speed effect from an apparent dependence on charge count.
3. **Recovery and intent.** Randomize lab access and outcome telemetry separately after a first miss. In a separate elicitation condition record a predicted reading and a possible disconfirming result before the experiment. Compare with an unprompted baseline. Asking may itself change behavior.
4. **Reliability and generalization.** Reverse A/B order in new independent repetitions. Use more paired layouts and independent laws before extending a population claim. Pin routes and snapshots where possible. Set retry rules, missing-data handling, the primary comparison and a stopping rule in advance. Retain both physical and harness outcomes.

For article context, [DiscoveryWorld](https://arxiv.org/abs/2406.06769) also distinguishes completing tasks from demonstrating knowledge. [BoxingGym](https://arxiv.org/abs/2501.01540) provides an example of evaluating experiment selection through expected information gain. That calculation requires a specified hypothesis space and prior. Our list of eight is a historical diagnostic, with no such prior. [Klayman and Ha (1987)](https://pages.ucsd.edu/~mckenzie/KlaymanHaPsychReview1987.pdf) explain why a positive test strategy need not imply confirmation bias. The observable choice of a bench setting is a safer claim here than an inferred motivation.
