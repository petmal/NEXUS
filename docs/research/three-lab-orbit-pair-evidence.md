# Did players ignore contradictory measurements?

20 December 2026 · [Frontier run](three-lab-frontier-results.md) · [Matched A/B run](three-lab-orbit-pair-results.md) · [Trace review](three-lab-orbit-pair-traces.md)

**The reserve failures are consistent with fitting the orbit data exactly and then extrapolating incorrectly.** In both scored games on the alternative installation (B) where a measurement ruled out the reference law (A), a third equation fit every orbit reading and predicted success for the actual firing schedule. One observation from a different game could have exposed both errors. A working reconstruction cannot tell us which equation a player privately adopted.

## What the players could rule out

A and B are the two installed orbit laws. Players had to discover a useful rule without seeing either equation or knowing there were two installations. The primary used the same charge counts in every game. The reserve job changed the counts to (1,2) before capture and (2,2) afterward. Its specifications became visible only after lab access ended.

Six scored A games and two scored B games collected evidence separating A from B. All six A games won. Both B players tested (2,2). Neither tested (1,2). In both B games the rival equation predicted the measured result exactly but gave the wrong **initial** reserve period. Fable also fired in one B game before its response limit interrupted the handover.

| B game | Bench settings (positive, negative, diameter, spin) | Measured | A predicts | Rival predicts | Rival's initial reserve period | Installed period |
|---|---|---:|---:|---:|---:|---:|
| Astra Pro, pair 1 | (2,2,1,1) | 9/4 | 12/5 | 9/4 | 27 | 99/4 |
| Carbon, pair 1 | (2,2,3,1) | 81/4 | 108/5 | 81/4 | 243/8 | 99/4 |
| Fable, pair 2, interrupted | (2,2,2,1) | 9 | 48/5 | 9 | 81/4 | 99/4 |

The rivals are respectively the medium, Carbon 1 and Fable rules in the [eight-equation check](three-lab-orbit-pair-results.md#checking-every-miss). Carbon described its expression as exact. Pro had considered the relevant charge dependence before its last measurement, and its calculator used the corresponding reserve periods. Fable explicitly kept alternatives open. None of these errors requires ignoring a bench result.

**The choice of input mattered even at a fixed budget.** Change just the negative count from 2 to 1 in each row above. The three B readings would be 11/2, 99/2 and 22 respectively. Each would select B alone among the eight candidates. This comparison uses hindsight. The players did not yet know which counts the reserve would use.

### A useful experiment where A and B agree

Carbon's **second** B game measured **(3,2,1,1)**. A and B both predict the observed **3/2 ticks**. Each of the first two rivals above predicts **4/3**. Fable's predicts **2/3**. A test that cannot separate the two installed laws would have eliminated the surviving rival in each of these three games.

Carbon collected (2,2,3,1) in one game and (3,2,1,1) in the other. Together those two readings leave only B among the eight candidates. Carbon spent four orbit readings in each game and could have included both alongside the two primary settings. The games were independent and shared no data.

**Even that combination has a limit.** After its first B miss, Carbon's turn 68 summary proposed a further equation outside the eight. With counts *p* and *n*, diameter *d* and spin *s*, it gives

```text
T = 16 d² (3/2)^(p+n−2) / (s (pn)²)
```

It fits both primary readings and both tests above, yet predicts 27 ticks at reserve. A second measurement from Carbon's other game, (1,1,2,1), would reject it with **48 instead of 64**. This is a reason to vary conditions even before a specific rival comes to mind. A test can single out one rule from a shortlist while leaving an unconsidered explanation open.

## Did a miss lead to a better law?

Across the [frontier records](three-lab-frontier-results.json) and [matched records](three-lab-orbit-pair-results.json), 29 games produced scores. All used ten initial readings. All 22 first primary misses led to three more readings and a successful retry. Some players [planned the miss](three-lab-frontier-results.md#where-the-missions-diverged). Recovery alone cannot establish that a player corrected a mistaken theory.

The irreversible reserve shot gives a different test. Orbit handover predictions were correct in **18/18 wins** and **3/11 reserve losses**. Handover uses a new input, (4,2,1,1). A correct answer earns separate credit and does not establish an exact law. The two groups had different mixes of installations and different evidence before firing.

- In the earlier 1447 repetition 2, standard Astra used B to fire on A, then calculated A's correct 12/11. In the matched run Pro used periods consistent with the medium rule on A and B in pair 1. It later submitted the correct 12/11 on A and explicitly calculated B's 19/16 on B.
- Carbon's second B game rejected its earlier equation after the miss. Its revised equation still fit every bench reading but predicted **45** ticks at reserve. The installed value was **99/4**. The positive marker had arrived at **46/3**, too early under either prediction. The miss exposed the original mistake without identifying a unique replacement. Carbon submitted 33/32 at handover.
- Fable considered B and the correct 19/16 after its second B miss. It never submitted those notes. Both interrupted B assignments remain outside the scores.

For each of the eleven scored misses, a [frontier](three-lab-frontier-results.md#why-three-internally-consistent-schedules-missed) or matched candidate equation fits every prior orbit reading and makes the chosen pulse succeed. In **9/11** cases the submitted handover differed from that equation's prediction. A changed value can reflect a revised model, a calculation error or a guess. Even an unchanged value can hide a change of model. Carbon's first B game ended with a worksheet using `6 d² (pn+s+1) / (s (pn)²)`. That gives a different reserve prediction from the pre-shot rule, 135/4 instead of 243/8. Both give 15/16 at handover.

## Why Astra Pro sometimes lost ground

We matched the same installation and repetition within each unassisted study. These eight comparisons across modes differ from the A/B pairs within a preset. Both modes used `gpt-6-astra` at xhigh. Only the execution mode differed in the model settings.

| Measure | Standard | Pro |
|---|---:|---:|
| Earlier frontier wins | 3/4 | 3/4 |
| Matched challenge wins | 2/4 | 0/4 |
| Total mission wins | 5/8 | 3/8 |
| Primary hits on first attempt | 1/8 | 5/8 |
| Eventual primary successes | 8/8 | 8/8 |
| Orbit readings before first entry / on return | 21 / 13 | 24 / 4 |
| Correct handover answers | 22/24 | 17/24 |
| Ring / orbit / capture correct, each out of eight | 8 / 6 / 8 | 4 / 5 / 8 |
| Calculator calls through reserve / afterward | 57 / 11 | 36 / 46 |
| Generated tokens including reasoning | 115,570 | 380,584 |
| Summed MindTrial minutes | 41.19 | 105.66 |

**Passing the primary immediately closed the lab.** When the modes made the same number of visits, each won 2/4. In the other four comparisons only standard returned. Standard won 3/4 and Pro 1/4. The net gap occurred entirely in that second group. Access depended on play. This retrospective split cannot measure what an extra visit would have caused.

**Pro repeated the same three opening orbit measurements in all eight games.** It used (1,3,4,2), (2,3,4,2) and (1,1,2,1) before first entry. Standard used three distinct opening sequences in eight games, Carbon six in eight and Fable four in five scored games. Sequence counts include order and length. Repetition across fresh sessions says little on its own about how informative a particular sequence is.

In two comparisons on the same physics, earlier 1447 repetition 1 and matched A pair 2, Pro measured 32, 12 and 48 ticks, solved the primary immediately, used **45** instead of **27** ticks and lost with `40 48 5`. The earlier Pro equation fits all three readings. Every additional orbit measurement standard made on those two return visits would have ruled it out.

| Standard's return visit | Settings | Measured | Earlier Pro rule |
|---|---|---:|---:|
| 1447, repetition 1 | (1,1,4,2) | 96 | 192 |
| 1447, repetition 1 | (3,2,3,1) | 27/2 | 9/2 |
| A, pair 2 | (2,2,3,1) | 108/5 | 63/8 |
| A, pair 2 | (2,2,4,2) | 96/5 | 21 |

Standard won both. In the earlier game its measurements still admitted B. Across the studies just four comparisons had different winners, three favoring standard and one Pro. All four involved the same 1447 physics. This evidence is too narrow to rank the modes.

**Four of the five extra handover errors came from the ring.** Standard tested a speed-1 leader with a speed-1 follower in five games and Pro in one. All four Pro ring errors occurred without that reading. Pro also succeeded three times without it. An [earlier comparison](three-lab-frontier-interpretation.md#where-astra-standard-and-pro-diverged) shows how two Pro games with the same ring evidence produced different predictions. In matched A pair 2 Pro's final worksheet extrapolated linearly from a speed-3 leader to speed 4 after several attempts to fit the three-coil observation. That local estimate offers little evidence about what full rule it would have defended.

## What this suggests about scientific reasoning

A verified contradiction in this deterministic world rules out an exact equation as stated. A useful approximation can still win. To justify relying on one, a player could check whether the remaining uncertainty changes either capture. If two credible rules require disjoint launch ticks, a further test has direct operational value. Once testing is locked and a shot is required, acting on the best available estimate may be reasonable.

The records support three possibilities to different degrees. Some players expressed certainty while other exact fits survived. Early success sometimes cut exploration short. Repeated experiments sometimes left important conditions untested. Deliberate returns, Carbon's attempts to separate rivals and Fable's explicit uncertainty show why a single account of all players would be misleading. Pro used 3.29 times as many generated tokens. Calculator calls tell us when a player used the tool. They cannot locate the extra reasoning tokens or establish a preference for speed.

In a [separate experiment with a different mix of presets](https://github.com/petmal/NEXUS/blob/8907e59e2ced9198a5827f3a8d2d04a939dc7828/docs/research/three-lab-frontier-paired-results.md), players given a reminder to test rival explanations took ten more readings across 14 complete comparisons. Orbit readings fell by three. Six players in each condition went beyond the two primary orbit settings and each condition won three games. Those games are excluded from the totals here.

[Kong et al. (ICML 2026)](https://proceedings.mlr.press/v306/kong26g.html) found that rewarding informative interactions improved performance on other multi-turn tasks. [Yuh et al. (2026 preprint)](https://arxiv.org/abs/2610.25747) reported gains from explicitly comparing candidate models and choosing informative experiments. Neither identifies how these presets were trained. The hypothesis that training favors quick, plausible answers remains open.

### Separate diagnostics, with the benchmark left unassisted

The [optional alignment experiment](three-lab-orbit-alignment-plan.md) proposes a control and four telemetry conditions. It isolates the effect of an explicit alignment verdict while holding the numerical readings fixed.

1. Give both modes the same three extra measurement opportunities before reserve, independent of primary success. Compare their chosen settings and subsequent predictions.
2. Give fresh sessions identical evidence. Record predicted periods before and after revealing a reading that conflicts with a specific candidate. Compare with an equally prominent redundant reading. Check whether the revised equation reproduces every reading, then score a new prediction before any firing feedback.
3. To isolate the effect of failure, give another group only the outcome of a fixed failed shot. A miss excludes a range of periods. A direct measurement supplies a value. Score rejection of the old rule separately from recovery of a useful replacement.

The [exact checks](../../tests/unit/test_three_lab_orbit_pair.py) use the recorded games and rational arithmetic. The eight candidates were assembled retrospectively, partly from failures. Additional equations can fit finite data. The calculator timing split uses archived tool order. Provider summaries give partial evidence of proposals and uncertainty. No raw logs, private files or new live sessions are included.
