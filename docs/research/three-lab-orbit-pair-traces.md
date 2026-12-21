# Why did Astra find B before B was installed?

[Game order and scores](three-lab-orbit-pair-results.md) · [Earlier 1447 records](three-lab-frontier-results.json) · [Matched games](three-lab-orbit-pair-results.json) · [Laws and apparatus](three-lab-orbit-pair.md) · [Evidence and revision across studies](three-lab-orbit-pair-evidence.md)

**Astra found a working B controller in a game that could not distinguish A from B on the evidence it collected.** In the later games, some players never collected that evidence. Others did, but a third explanation still fit. The logs show examples of physical analogies and premature confidence. They provide much weaker evidence for a systematic preference for A.

## Replay of the original discovery

In the earlier 1447 study, both standard Astra games actually ran A. In repetition two, Astra's calculator explicitly evaluated B for both reserve states and it submitted `20 39 5`. The five orbit readings were 32, 12, 48, 32 and 24 ticks. Both equations predict all five exactly.

We replayed the recorded commands unchanged against both installations with fresh verifier secrets. The observable states and action results matched through the configuration of the reserve shot. The first difference came when the player fired.

| Historical standard Astra game | Original reserve setting | Replay on A | Replay on B |
|---|---|---|---|
| 1447, repetition 1 | `23 27 4` | Won | Positive miss |
| 1447, repetition 2 | `20 39 5` | Positive miss | Won on negative passage 4 |

The second recording still submitted A's orbit handover, 12/11, after using B to fire. Handover accuracy is scored separately. These replays test fixed actions and add no live wins. The new sessions had no access to either earlier calculation.

## Who deliberately tested a competing prediction?

A measurement can distinguish A and B even if the player had different candidates in mind. The players received neither equation. The table shows the positive and negative counts of all distinguishing readings, in order. Diameter and spin are omitted because they cannot change whether A and B disagree at a given count pair.

| Preset | Pair 1 · A | Pair 1 · B | Pair 2 · B | Pair 2 · A |
|---|---|---|---|---|
| Astra xhigh | (2,2) | None | None | (2,2) twice |
| Astra xhigh Pro | None | (2,2) | None | None |
| Fable max | (3,3) | Interrupted before one | (2,2), then interrupted | (3,3), (2,2) |
| Carbon high | (2,1), (2,2) | (2,2) | None | (2,1), (3,3) |

There were **12 distinguishing readings in 60 orbit experiments across 8/14 scored games**. This happened in 6/8 A games and 2/6 B games. Only Carbon in its second A game did it before first entering the core. The other seven first obtained that evidence on a return visit. One additional interrupted Fable game collected a distinguishing reading.

**Carbon deliberately tested rival formulas.** In its first B game, the summary on conversation turn 54 proposed `(2,2,3,1)` to separate competing predictions. The lab returned 81/4. A gives 108/5, so A was ruled out. On turn 56 Carbon treated a different expression as settled. That expression also gives 81/4 but predicts an initial reserve period of 243/8 instead of B's 99/4. It fired at 26 instead of 20. The experiment answered a narrower question than the player needed to solve.

**Pro had a similar problem.** Its first B game measured `(2,2,1,1)` and got 9/4. A predicts 12/5. On conversation turn 34, before that measurement, Pro had considered a charge factor proportional to `p²n/(p+1)`. Scaled to the primary readings, that candidate also gives 9/4. The reserve calculation used periods consistent with it. The correct B expression is visible in the handover calculator call after the miss. The [numerical comparison](three-lab-orbit-pair-results.md#why-a-distinguishing-measurement-can-still-leave-a-wrong-answer) shows why this matters.

**Fable kept alternatives open.** In its second B game it compared predicted outcomes before choosing `(2,2,2,1)`. Several rules survived the measured nine ticks. Its summaries weighed which simple power laws a designer might use. After the miss its last summary explicitly considered B, including the correct initial period and handover value, alongside other equations. The response reached the token limit before a submission. The first B interruption happened before any distinguishing observation.

## Did familiar physics favor A?

The summaries explicitly mention familiar physics while proposing and judging formulas. Their influence on the final choice is harder to establish.

- Original Astra considered a Newtonian analogy before producing B. In the new A games Astra considered symmetry and simple polynomials. Both laws are symmetric in the two counts and scale as diameter squared divided by spin. Those preferences alone cannot pick A.
- Carbon's second B summary invoked Kepler and Coulomb to justify a rule it described as exact. It used a period proportional to diameter cubed at fixed counts and spin. [Kepler's third law](https://science.nasa.gov/learn/basics-of-space-flight/chapter3-3/) relates the **square** of the period to the cube of the semi-major axis. The analogy was mistaken and the selected rule differed from both A and B. The summary cannot establish whether the analogy generated the rule or rationalized it.
- Fable also considered familiar physical analogies, sometimes discarding them because their predictions conflicted with the readings or the expected arithmetic of the puzzle.

Only **two of six scored B submissions** would have won on A. Two others got the A positive tick but missed its negative inlet. Two fit neither installation. The cases support premature commitment to several plausible fits. They do not show six players all defaulting to A.

### Why the form of the equation matters

The original B-producing session and all four scored B sessions without distinguishing evidence reduce to the same three unordered count pairs **if** we assume charge symmetry and the common diameter and spin scaling. Let *T* be the measured period, *p* and *n* the counts, *d* the diameter and *s* the spin.

| Counts, ignoring order | `12 d² / (s T)` | `s T (pn)² / (2 d²)` |
|---|---:|---:|
| (1,1) | 1 | 6 |
| (1,3) | 3 | 18 |
| (2,3) | 8 | 27 |

The first column of numbers fits A's `2pn − p − n + 1`. The second fits B's `(p+n)² + 2`. The apparatus calls for speed, which is proportional to inverse period at fixed diameter. That makes the first representation a plausible starting point. The second also yields a simple pattern. We chose these transformations retrospectively. They illustrate how the same observations can suggest different rules.

[Si et al. (ACL 2023)](https://aclanthology.org/2023.acl-long.632/) found systematic preferences when multiple features explained the same examples. [Shojaee et al. (ICML 2025)](https://proceedings.mlr.press/v267/shojaee25a.html) designed an equation-discovery benchmark to reduce the influence of memorized formulas. Neither study tested these NEXUS sessions or identifies the origin of these players' preferences.

## How to test the training hypothesis

Give fresh sessions identical measurements in two presentations, one with the original physics vocabulary and one with neutral variable names and the same definitions. Hold the numbers, allowed operations and budgets fixed. First record the two reserve period predictions from the ambiguous measurements. Then reveal `(2,1,4,2)`, which gives 48 under A and 44 under B, and record the revised predictions before firing. Compare A, B and other predictions separately. A vocabulary effect would support a role for semantic cues. Identifying a specific training source would still require additional evidence.

This review cross-checked the original and matched archives against the published hashes. It used completed actions and calculator expressions for numerical claims and provider-generated summaries for evidence of proposed tests and analogies. Summary coverage varies by provider. Missing text cannot establish that a candidate was never considered. Raw logs and private game files remain excluded.
