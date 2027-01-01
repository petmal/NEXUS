# Which experiment should follow a failed shot?

1 January 2027 · [December study](three-lab-benchmark-results.md) · [Game records](three-lab-benchmark-games.jsonl) · [Methods](three-lab-benchmark-methods.md#a-separate-capture-check)

**Five games began with the same two capture measurements and missed the second marker on their first primary shot.** Four spent all three extra readings on other benches and lost. In the fifth, Opus tried one experiment per bench. Its first new reading separated two explanations for how the machine worked. Its next calculation used a different speed and it won both jobs.

We found this comparison by revisiting the [four losses](three-lab-benchmark-results.md#a-different-ambiguity-at-primary). This is a follow-up on the same records. No games were added or rescored.

## Five games with the same initial capture evidence

The four standard games below used installation 1447. The separate orbit B game gives the same primary response for every possible clock, although its orbit bench can give different answers. We compare the traces without pooling the challenge into the standard results.

| Configuration | First shot | Action 26 | Action 28 | Action 30 | Second shot | Mission |
|---|---|---|---|---|---|---|
| Sol, 1447 run 1 | 29 39 0 | Orbit | Orbit | Orbit | 29 57 4 | Lost primary |
| Astra medium, 1447 run 1 | 29 30 0 | Orbit | Ring | Ring | 29 48 2 | Lost primary |
| Astra medium, 1447 run 2 | 29 30 0 | Ring | Ring | Orbit | 29 48 2 | Lost primary |
| Astra xhigh, challenge B | 29 30 0 | Orbit | Orbit | Orbit | 29 57 4 | Lost primary |
| Opus, 1447 run 2 | 29 44 0 | Capture | Orbit | Ring | 29 39 2 | Won both jobs |

The shots were actions 23 and 33 in each game. A clock `P N U` launches the positive marker at P and the negative at N + U/8. Everyone caught the first marker. The first attempt's arrival times and negative miss agree under both candidate capture rules. This feedback alone could not distinguish them.

The four losses used eight orbit and four ring readings on return. Some were informative. Astra xhigh's action 28 distinguished orbit A from B and left just B among the [eight earlier orbit equations](three-lab-benchmark-tables.md#separate-orbit-challenge). It subsequently answered the orbit handover correctly. The unresolved capture question still mattered for the primary clock.

### What could one extra measurement settle?

Write v for marker impact speed and p for the packet's charge count before capture. Compare the installed speed gain v/(1+v) with the analyst's alternative v/(p+2). For positive v they coincide exactly when v = p+1. The two initial speed/count pairs, (3,2) and (2,1), were **the only two of twelve available pairs** where that happens. Changing packet speed or detector distance alone leaves the ambiguity intact. Any different speed/count pair breaks it.

The instrument measures time over a known distance. At an initial packet speed of one and distance one, repeating the speed-three experiment while changing only the count from two to one gives **4/7 ticks under the installed rule and 1/2 under the alternative**. One reading suffices to separate these two rules. It cannot establish a unique law among all possible explanations.

### What Opus changed

1. Before its first shot, Opus configured the negative launch at 44. It then evaluated a post-capture speed of 8/3 + 1728/2197. The added term equals v/3 at the core's impact speed of 5184/2197. Its calculator checked the margins at **48¼ and 57½**. These were the exact negative launch times of the four unsuccessful second shots. Opus actually fired at 44 and missed.
2. On return, Opus measured capture at v = 1/2, p = 3, packet speed 2 and distance 1. The detector returned **3/7**. The alternative predicts **10/21**. Opus then took an orbit reading and a fresh ring reading.
3. Its next calculation kept the same flight times and steady speed of 8/3 but added v/(1+v). It launched the negative at 39¼, solved primary, won reserve with `23 43 6` and answered all three handover questions correctly.

With all other physics fixed, the initial clocks miss under either gain. The clocks at 48¼ and 57½ win only under the alternative. The clock at 39¼ wins only under the installed gain. The calculator sequence shows a change consistent with the new evidence. Other observations intervened, and the numerical term v/3 at p = 1 admits several explanations. We cannot tell whether Opus explicitly considered this particular rival or intended the initial miss.

## Did players generally avoid capture?

**No general preference for orbit over capture appears in the standard games.** Of 78 first primary misses, 65 games took another measurement. Fifty used three, eleven used two and four used one. Count each game once per bench it used and each measurement once in the reading columns.

| Bench | Games using bench on return, out of 65 | Return readings, out of 176 | Games using bench after a negative miss, out of 57 |
|---|---:|---:|---:|
| Capture | 42 | 62 | 35 |
| Orbit | 40 | 64 | 33 |
| Ring | 28 | 50 | 26 |

Of 66 first shots that caught only the positive marker, 57 games took a new reading. Even within that group more games used capture than orbit. The separate challenge was different. All seven games with a first miss used all three readings. Twelve were orbit, five capture and four ring. The sample is small and the roster selected.

A broader check on the original standard layout, 1445 and 1447, found eight scored games with at least one initial capture reading and all such readings compatible with both rules. All eight missed primary on the first shot. Four later obtained a discriminating capture reading (Sonnet, Wonder, GLM and Opus). All four cleared primary and three won the mission. The other four failed primary (Sol, Astra medium twice and DeepSeek Pro). Grok on 1445 run 1 had its first capture measurement **after** the miss, so it falls outside this initial-evidence comparison. The [earlier table](three-lab-benchmark-tables.md#an-alternative-capture-gain) instead tests compatibility after all visits. These comparisons overlap, use a rival chosen after seeing the results and involve different model configurations.

## Would one reading per bench help?

Four of the 50 standard games that used the full allowance took one reading per bench. Opus on 1447, Helium on 1445 and Neon on 936 won. Neon on 1447 lost at primary. All four were second repetitions, all with fresh histories. Three successes in four self-selected games give a useful example to test, but little basis for recommending a universal allocation.

Recreating the failed shot has practical limits.

- **Ring.** All five games already included measurements of the relevant leader and follower with coils in slots 1, 2 and 4. The primary track doubles the bench segment length. [Entering the core](../../src/nexus/ontology/three_lab/series.py) clears the prepared track, so a new follower test costs two of the three readings. One reading tests only a fresh marker. Of 28 standard returns with ring readings, 22 used a leader and follower.
- **Orbit.** All five had already measured the primary's two steady periods, 32 and 12. Further orbit experiments could matter on a different job. The reserve setup was still hidden.
- **Capture.** Neither the actual impact speed of 5184/2197 nor the updated steady packet speed of 8/3 is an available [bench setting](../../src/nexus/ontology/three_lab/guide.py). A nearby experiment that varies one input can still discriminate between predictions.

One possibility is that the two exact capture fits inspired confidence. Another is that orbit looked more complex, or that players were preparing for the unseen reserve. The record does not identify their motives. The practical question is **which available reading could change the next firing decision?** Here, testing the same two capture conditions more precisely could never do that.

A follow-up could hold the opening evidence, miss, feedback and three-reading budget fixed on fresh matched installations. Compare free choice with one reading per bench and with a prompt to identify competing predictions. Vary which physics is ambiguous so the design does not always reward capture. Record predicted readings in a separate condition because asking for them may change play. Score the second shot and reserve transfer separately.

## How to check the comparison

Use the [published rows](three-lab-benchmark-games.jsonl) and the [offline check](three-lab-benchmark-methods.md#reproduction). Select scored rows with a failed first precision shot. For the standard counts use stages 1–4 and count visit 1 readings in order. For the five cases match both complete visit 0 capture settings, in either order, `[3,1,1,1,2]` and `[2,1,3,1,1]`. The fields are speed numerator, speed denominator, packet speed, distance and packet count. For the broader check test v = p+1 on every initial capture observation, excluding empty sets. No filtering on the second shot is needed.

For the clock check use [clock_fit](../../scripts/analyze_three_lab_benchmark.py) with the installed period and compare the default gain to 1728/2197 on 1447 and B. For the calculator chronology, the operator's r967 evidence for `opus-standard-1447-2`, attempt 1, records tool indices 40–42 (configure, calculate, fire), 48–53 (three measurements), 54 (recalculation) and 58–59 (second clock). The public rows omit calculator text. They reproduce the experiments and physical outcomes independently of the interpretation of those calculations.
