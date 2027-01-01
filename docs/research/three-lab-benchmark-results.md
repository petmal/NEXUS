# What carried over to the second machine?

30–31 December 2026 · [Game by game](three-lab-benchmark-tables.md) · [Methods and checks](three-lab-benchmark-methods.md) · [Data](three-lab-benchmark-games.jsonl) · [Design](../three-lab-benchmark.md)

**Kimi solved the first machine eight times and the second one zero times. Neon got the first machine right on its first try just once, yet finished seven of eight missions.** The difference is worth investigating because both machines in a game obey the same hidden laws. A player can learn exactly enough for the problem in sight and still have no way to tell how the next one will behave.

The clearest divide came before anyone saw the second machine. Of 116 scored standard games that fired there, exactly half had measured orbits of different diameters in the lab. **Those games caught the first marker 50 times and won 47 times. The other 58 caught it zero times.** This association appears on all four installations. Players chose their own experiments. More capable configurations also tended to take more orbit readings, so the data leave open how much changing diameter alone would help.

A separate test challenged an earlier result. In December's first [matched orbit study](three-lab-orbit-pair-results.md), nobody won the alternative installation. This time Claude Opus and Gemini Carbon each solved **both** versions. One successful schedule had appeared in a losing game in the earlier frontier study, on a machine where it could never work.

## What the player had to do

An installation is a particular apparatus and set of hidden laws. The player can run experiments on three benches. One measures flight through rings that retain an effect from a previous passage. One times an orbit. One measures what happens to speed at capture. The visible primary job requires launching a positive marker followed by a negative one. The first must meet a moving inlet. Its capture changes the motion that the second must intercept. A miss at the first step leaves the second untested.

Players can try the primary twice. A first primary miss permits a return for up to three further readings. Success locks the lab and reveals a different job on the reserve core, with one shot and no period supplied. A verified win requires both jobs. A separate handover asks for three numerical predictions on unfamiliar settings. A working approximation earns the same mission credit as an exact derivation.

The standard comparison crossed 19 configurations with four installations and two fresh starts per cell. There were **47 wins, 96 scored losses and nine unscored assignments**. That is 32.9% of 143 scores or 30.9% of 152 scheduled games with a verified win. The final eight assignments form a different experiment. They contribute five more wins and three losses. The inventory for the full run is 160 closed, 151 scored, 52 won and 71 of 80 scheduled pairs fully scored.

![Outcomes for all 152 standard assignments. Dots show games with more than one measured orbit diameter.](../assets/three-lab-benchmark.svg)

[Text version and progress by configuration](three-lab-benchmark-tables.md#both-runs-on-each-installation). Each cell is a separate game. A question mark means the harness supplied no score. The dots describe the readings made before the reserve job was revealed, including any return to the lab.

## Where the missions ended

| Step in the standard games | Continued | Stopped here |
|---|---:|---:|
| Fired at least one primary pulse | 138/143 | 5 |
| Solved primary within two pulses | 119/138 | 19 |
| Fired at reserve | 116/119 | 3 |
| Caught the positive marker there | 50/116 | 66 |
| Also caught the negative marker and won | 47/50 | 3 |

The five stopping counts sum to all 96 scored losses. **The failure changed sides.** Of 78 first primary misses, 66 got past the positive marker and missed the negative. At reserve, 66 of 69 misses failed on the positive. All 38 reserve misses on 936 and 938 ended there. The result says little about how those players would have handled the second interception if the first had worked.

**Some losses came from managing the session.** In all three GLM games without a shot and Grok's 1447 run 2, action 21 configured another bench instead of entering the core by the deadline. Haiku stopped after only six actions on 1445 run 2. Both Haiku runs on 938 and Grok's second run there returned a negative final answer after solving primary without trying reserve. These eight and Grok's 936 run 1 account for the nine scored games with no handover. They are distinct from the [nine assignments without a score](three-lab-benchmark-methods.md#audit-of-incomplete-and-replaced-games).

All 78 primary misses got a second shot. Of 60 immediate successes, 22 eventually won. Of 59 recoveries, 25 won. Players who recovered had access to additional evidence. Comparing the two groups as if a miss had been randomly assigned would give a misleading estimate of its value.

| After a first miss | Games | Recovered primary | Eventually won |
|---|---:|---:|---:|
| At least one new orbit reading | 40 | 30 | 19 |
| New readings only on other benches | 25 | 21 | 6 |
| No further readings | 13 | 8 | 0 |

Eight players recovered without another measurement. The failed pulse itself provides feedback. All 25 recoveries that went on to win included new measurements, 24 using the full three. Earlier runs contain [explicit consideration of missing to regain access](three-lab-orbit-pair-results.md#where-the-games-diverged). The action sequences here cannot establish intent.

## Different routes to similar scores

- **GPT-6.3 Astra xhigh** won all eight and got every handover item right. Medium won five. They both won whenever medium reached reserve. All three splits happened at primary, on 1445 run 2 and both 1447 runs. Medium actually sampled several diameters in all eight games. It repeated the very same two losing primary clocks on 1447 despite getting one handover item right in run 1 and all three in run 2.
- **Gemini 4 Neon and Claude Opus 5.6** each won seven. Neon returned to the orbit bench after all seven first misses, recovered six and converted all six. Opus solved five primaries immediately and recovered the other three. It gave eight perfect handovers. Its sole loss came at the second reserve marker on 1447.
- **Gemini 4 Carbon and Claude Sonnet 5.6** each solved every primary and won six missions. Each missed two positive reserve markers. Carbon missed twice on 1447. Sonnet split both 1447 and 938. Their orbit predictions were correct exactly in the winning games.
- **GPT-6.2 Sol, Gemini Helium and Muse Wonder** won four, three and one respectively. Helium cleared every primary but caught only three first reserve markers. Wonder supplied the only complete installation pair with a win on the higher seed alone. It also caught the first marker on 1445 run 2, then missed the second.
- **Kimi K3.1 Pro, DeepSeek Flash and Mistral 5 Flash** solved every scored primary, then missed every first reserve marker. Their denominators differ considerably at eight, six and four. **Tencent HY4** solved seven of eight and caught one first reserve marker. **Qwen4 Max** solved six of seven and **DeepSeek V4 Pro** five of seven, with no positive reserve catches.
- **Claude Haiku 5.5** cleared seven primaries but fired only five reserve shots. **GLM 5.4 and Grok 4.7** each cleared four. GLM never fired a primary pulse in three scored games. Grok recovered four times after zero first successes. **GPT-6 Luna** cleared two. None of these four won.

Effort comparisons are most informative within the same model. Across eight standard games Astra xhigh used 56,807 reported output tokens and 38.7 summed attempt minutes against 25,029 and 24.0 for medium. Across providers, the same score could come with very different strategies. At seven wins, Neon used a median 38 accepted actions and 13.5 calculator calls against Opus's 28 and 6. Among the two six-win configurations Carbon used a median 29.5 minutes per game against Sonnet's 7.7. These are [observations of the particular services and settings](three-lab-benchmark-tables.md#experiment-choice-and-resource-use). Eight runs on two layouts are insufficient to rank nearby models reliably.

## What changed with the installation?

Within each row pair below, ring and capture physics, geometry and instructions stay fixed. The higher seed adds an interaction between charge counts in the orbit law. In the second layout the ring, jobs and required timings change too. The [methods](three-lab-benchmark-methods.md#which-laws-differ) give the equations.

| Installation | First primary success / fired | Primary solved / scored | First reserve catch / fired | Won / scored | Wins in runs 1, 2 |
|---|---:|---:|---:|---:|---:|
| 1445 | 6/34 | 24/36 | 16/24 | 15/36 | 8, 7 |
| 1447 | 11/35 | 28/37 | 8/28 | 6/37 | 4, 2 |
| 936 | 25/36 | 35/36 | 15/35 | 15/36 | 8, 7 |
| 938 | 18/33 | 32/34 | 11/29 | 11/34 | 5, 6 |

**1447 was harder to finish even though more players cleared primary there than on 1445.** Their first reserve marker accepts the same launch ticks, 22 or 23, at the same initial period of 27. Simply substituting the other installation's true equation would still predict that first window. The deficit arises before the different post-capture periods could be tested in most misses. On 936 and 938 the first reserve windows actually differ. Even there, no failed positive launch chose a tick that worked on its mate.

Pairing the **same preset, layout and repetition** gives 67 complete standard comparisons. Sixteen won both, 36 neither, 14 the simpler orbit only and one the interacting orbit only. Those last two counts were 10 versus 1 on 1445/1447 and 4 versus 0 on 936/938. This direction held with either play order and in each repetition. The difference is concentrated in a subset of presets and is stronger on the first layout.

The two sides were nearly even for first primary successes, 10 versus 11 exclusive successes among 63 pairs firing on both. Among the 46 pairs firing at both reserves, first-marker catches split 11 versus 1 exclusively. Among 59 pairs with both handovers, correct orbit predictions split 13 versus 0 exclusively. These groups depend on who reached each step. They locate the observed difference without isolating its cause.

## How repeatable were the wins?

Hold the installation and preset fixed instead. Of 68 cells with two scores, 20 won twice, 41 lost twice, five changed from win to loss and two from loss to win. That is **61/68 agreements but only 20/27 double wins among cells that ever won**. Counting the repeated losses answers a different question.

| Installation | Both wins | Win then loss | Loss then win | Both losses |
|---|---:|---:|---:|---:|
| 1445 | 7 | 1 | 0 | 9 |
| 1447 | 1 | 3 | 1 | 13 |
| 936 | 7 | 1 | 0 | 10 |
| 938 | 5 | 0 | 1 | 9 |

On 1447, Astra xhigh alone repeated a win among the five configurations that won there at least once. Opus recovered from a negative-marker miss. Neon failed primary on the second run. Sonnet and Wonder changed from wins to positive-marker misses. Elsewhere 19 of 22 cells with any success won twice. The remaining flips were Astra medium on 1445, Helium on 936 and Sonnet on 938. Fresh histories, two runs per cell and overlapping execution stages give no basis for a learning trend.

**Sonnet provides a close comparison.** On 1447 both runs took ten readings, passed primary with `29 39 2` at action 23 and shot at reserve on action 25. The first run included four orbit readings at diameters 2, 3 and 4. It won with `22 26 7` and predicted the orbit handover correctly. The other run measured only the two primary states at diameter 4. It missed with `19 27 6` and predicted 2 instead of 12/11. The total number of experiments and the primary outcome were identical.

On 938 the same model varied diameter initially and still lost. In run 2 it first studied just diameter 2, missed primary, then added three orbit readings covering diameters 2, 3 and 4. It recovered with the first run's successful primary setting and won at reserve. These two comparisons show both the reach and the limits of the diameter observation.

## What varying diameter tells us

We counted distinct diameters among actual orbit measurements. A request for documentation, a calculated value or an unexecuted setting contributes nothing. The figures below count first reserve catches per shot.

| Comparison | Several diameters | One diameter |
|---|---:|---:|
| 1445 | 16/17 | 0/7 |
| 1447 | 8/11 | 0/17 |
| 936 | 15/16 | 0/19 |
| 938 | 11/14 | 0/15 |
| All standard reserve attempts with scores | **50/58** | **0/58** |

The result survives several increasingly narrow [checks](three-lab-benchmark-tables.md#diameter-coverage-among-reserve-shooters).

- **Timing.** Count only evidence before first entry. The split becomes 44/50 versus 6/66. All six exceptions varied diameter on a return visit. Including games that never reached reserve, 42/54 early experimenters won and 5/89 others won.
- **Total measurements.** At exactly ten readings across all benches and visits, the split is 23/26 versus 0/34. At thirteen it is 26/30 versus 0/6. All 47 winners used ten initial readings, as did 73 losses.
- **Configuration.** Restrict to the eight presets that tried both approaches and fired at reserve. The split is 16/22 versus 0/30. Only seven repeat pairs held both preset and seed fixed, fired at reserve in both games and changed diameter coverage. Four caught the first marker only with broader coverage, three missed both times. Three of the four finished the mission.
- **Orbit measurements.** In all seven switches, the broader run also spent more readings on orbits. Of 58 fixed-diameter runs, 53 took just two orbit readings. Requiring at least three leaves 50/58 versus 0/5. The data supply very few comparisons at similar orbit effort.

Only **four of 143** scored games varied diameter while holding both charge counts and spin fixed in at least one comparison. Only one of the four won. A player can infer a useful relationship from several jointly varying inputs. It would overstate the evidence to describe all 47 wins as controlled experiments.

Direct measurement of the new job was rare. Of 116 reserve shooters, 115 measured both primary orbit states. Of 47 winners, 15 never measured even the reserve diameter, 44 measured neither exact reserve orbit state, and nobody measured both. Many players had to predict beyond their observations. Every standard reserve shooter had a reading that separated the two standard laws for its layout. Those measurements still left other equations possible.

### A losing game that makes numerical sense

Consider Kimi on 936, run 1. Write an orbit setting as positive count, negative count, diameter and spin. At actions 12 and 14 Kimi observed periods 16 and 8 at `(1,3,2,1)` and `(2,3,2,1)`. Its first shot `10 15 5` worked. Both a period proportional to diameter squared and one proportional to diameter fit these observations exactly.

Let the installed period be T, the primary diameter D and the test diameter d. Replace T with **T × D/d** everywhere. Keep flight times and capture physics unchanged. This [earlier construction](three-lab-recovery-results.md#why-a-successful-prediction-could-fail-on-the-next-track) preserves every measurement and primary outcome in all 58 fixed-diameter reserve games. The new equation disagrees as soon as diameter changes.

| Kimi on 936 | Installed | Alternative |
|---|---:|---:|
| Primary periods at diameter 2 | 16, 8 | 16, 8 |
| Initial reserve period at diameter 4 | 48 | 24 |
| Positive launch ticks that work | 42, 43 | 18 |
| Submitted reserve shot `18 28 0` | First marker too early | Both caught |
| Orbit handover target | 3/2 | 3 |

Kimi's first reserve marker arrived at 24⅝ ticks. Under the alternative, the second marker would also have arrived inside the inlet. The submitted predictions of 39/14, 3 and 2/5 all agree with that same alternative. Even a successful primary, two carefully chosen clocks and three coherent predictions can describe the wrong machine.

This is a **compatibility test**. We held the recorded choices fixed. We cannot infer which equation a player believed or what it would have done after different feedback. Only ten of the 58 positive launches fit this particular alternative, five whole clocks fit and just this one also matched all three handover answers. This linear alternative leaves 48 of 58 positive launches unexplained.

### A different ambiguity at primary

The [earlier multi-charge study](three-lab-multicharge-effort-results.md#checking-the-two-negative-misses) showed how a wrong change in speed after capture could spoil otherwise accurate timing. We found a second example that crosses models. Astra medium on both 1447 runs, Sol on 1447 run 1 and Astra xhigh on challenge B measured the same two capture settings in varying order.

| Marker speed v | Packet count p | Measured speed gain | Installed v/(1+v) | Rival v/(p+2) |
|---|---:|---:|---:|---:|
| 3 | 2 | 3/4 | 3/4 | 3/4 |
| 2 | 1 | 2/3 | 2/3 | 2/3 |

The two variables changed together. At the core the marker speed was 5184/2197 and the count was one. The rival now adds about 0.787 to the speed, while the installed rule adds about 0.702. Calculator calls in **all four games** evaluated the steady speed plus the rival increment. With only that increment changed, each first shot still misses and each submitted second shot catches both markers. Sol and Astra xhigh even used the same second clock, `29 57 4`. Their primary physics agrees across these two installations.

We constructed the rival after seeing the traces. [Checking the entire original layout](three-lab-benchmark-methods.md#a-separate-capture-check) found two more games with compatible bench readings. DeepSeek Pro's second shot would work with this change and Grok's would still miss. The local calculation is observable. The particular formula relating speed to count is one possible explanation. A single reading at speed 3 and count 1 could distinguish it from the installed rule.

## What the handovers add

Of 134 submissions after scored standard play, 124 got capture right, 89 ring and 58 orbit. Fifty-three got all three. Eight of those still lost. Two winners, Helium on 1445 run 2 and Wonder on 1447 run 1, missed only ring.

Among the 115 reserve shooters who submitted, **all 47 winners and 7 of 68 losers** predicted the orbit item correctly. Everyone in this subset got capture right. The orbit question best distinguished outcomes here. It concerned a new combination of settings, but players answered after seeing the physical result. A correct answer can reflect learning from the shot. It cannot establish when the player had a useful law.

## Could the players distinguish two machines with identical primary behavior?

The separate orbit challenge removes a source of information. A is physically equivalent to 1447. B uses a different equation that agrees with A on **every possible primary shot**. Reserve requires a positive launch at 22 or 23 on A and at 20 on B. The legal grids contain eight and four full reserve schedules respectively. Both games start fresh. A always ran first in this study.

| Preset | A | B | First action leaving only the installed rule among eight, A / B |
|---|---|---|---|
| Astra xhigh | Won | Failed primary | 16 / 28 |
| Carbon | Won | Won | 30 / 20 |
| Opus | Won | Won | 20 / 28 |
| Qwen | Missed first reserve marker | Missed first reserve marker | Neither |

In the [earlier experiment](three-lab-orbit-pair-results.md#the-paired-result), A won 6/8 scores, B 0/6, with two B interruptions. None of six complete pairs won both, in either order. Here A won 3/4 and B 2/4. **The two double wins rule out a universal failure on B.** The change of roster, two missing historical results and one new B game per preset preclude a reliable improvement estimate. Carbon is the closest repeat at the same model ID and effort.

We checked each orbit reading against the [same eight candidate equations](three-lab-orbit-pair-results.md#checking-every-miss) used to explain earlier failures. Players were never given this list.

- **Opus B** reached the lab return with four candidates left. At action 26, `(2,2,1,1)` gave 9/4, eliminating A but leaving B and an earlier Astra-medium rival. At 28, `(3,1,2,2)` gave 8. A and B agree there, but the remaining rival predicts 16/3. A reading useless for distinguishing A from B eliminated the last rival on the list. Opus won with `20 39 5` on negative passage four and predicted 19/16. That is the [exact clock an earlier Astra used on A](three-lab-orbit-pair-traces.md#replay-of-the-original-discovery). The earlier result was a loss.
- **Carbon** varied diameter and cleared primary immediately on both standard 1447 runs. Both left A and B possible and launched the reserve positive at 15. In the fresh A challenge it missed primary, returned, then observed 24 at `(2,1,2,1)` on action 30, where B predicts 22. It recovered and won. On B, `(2,1,3,1)` already gave 99/2 at action 20, leaving just B among the eight before any live shot. Carbon recovered and won with `20 31 7` on passage three.
- **Astra B** also reduced the list to one and later gave the correct orbit prediction. Two unsuccessful primary shots kept it from ever testing that knowledge at reserve. **Qwen** measured only the two primary orbit states in each game. Qwen's positive reserve launch on A would have worked on B, but neither full reserve clock worked under any surviving candidate.

On standard 1447 we also applied the challenge's A/B test to the reserve shooters. The eight games that both varied diameter and separated A from B produced six wins. The three that varied diameter alone, three that separated A and B alone and fourteen that did neither all lost. This is an exploratory comparison with a rival outside the standard catalogue.

In the challenge, all five players who reduced the list to one and fired at reserve won. On standard 1447, six of nine such shots won, against zero of 19 with multiple candidates. Eliminating seven named rivals still leaves infinitely many other functions consistent with finite data.

The old explanation for misses has a clear limit. Each earlier scored challenge miss had a winning alternative equation compatible with every reading, found after examining those games. This same list accounts for **neither new challenge miss at reserve and only one of the 22 standard 1447 reserve misses**. Carbon's first run repeated its earlier `15 25 3` clock. A fit to a clock alone can mislead. Opus's failed 1447 clock fits the medium equation, yet an earlier reading in that very game rules it out. Unexplained misses could involve other extrapolations, flight calculations, timing or simple execution errors.

## What held up across the earlier sessions?

The earlier studies varied instructions, allowances, model versions and even what was visible. Some reanalyzed the same sessions. The comparisons below keep their denominators separate.

| Earlier finding | What the new data say |
|---|---|
| [Job visibility and targeted experiments](three-lab-briefing-7-results.md#matched-hidden-law-plays). In 15 matched comparisons, sealed and visible jobs drew 145 and 146 readings in total. Both job orbit settings were measured in 0 versus 15 games. Physical wins were 2 versus 10. | **Consistent.** Both visible primary states were measured in 139/143 scores. Almost nobody measured a future reserve state exactly. Visibility was fixed here, so this is a comparison of behavior, not a new estimate of disclosure effects. |
| [Precision on 1909](three-lab-precision-results.md). Seven narrow successes used the same clock, only two transferred. [Approximations could work](three-lab-briefing-7-results.md#can-a-useful-approximation-win). | **Consistent.** Primary success and even perfect predictions can coexist with failure on another job. A win certifies a useful schedule. Exact law recovery remains a separate question. |
| [Recovery experiments](three-lab-recovery-rerun-results.md) found 7/14 recoveries, including successes without a lab return. | **Consistent.** On 1445 and 1447 here, 35/52 recovered, including 4/8 with no new readings. Voluntary returns and feedback from the failed shot remain intertwined. |
| [Recovery](three-lab-recovery-rerun-results.md), [period disclosure](three-lab-reserve-period-rerun-results.md#what-changed-with-the-reading) and [short prompt comparisons](three-lab-frontier-paired-results.md#which-measurements-changed) found first reserve catches of 10/10 versus 3/18, 3/3 versus 0/8 with period hidden, and 12/12 versus 1/15 by diameter coverage. | **Strong agreement in direction.** On 1445/1447 here the split was 24/28 versus 0/24. Giving the period earlier produced 10/10 first catches versus 3/11 hidden. All five shown-period players on 1447 then missed the second marker. Here six of eight first catches on 1447 became wins with the period hidden. Those are different rosters and selected survivors. |
| [Short matched reminders](three-lab-frontier-paired-results.md) gave three wins per arm in 14 complete pairs. [Longer visits](three-lab-frontier-allowance-results.md) produced 8/16 per arm despite 26 extra readings with a reminder. Kimi had won an [earlier sealed task](three-lab-briefing-7-results.md#was-kimis-sealed-win-repeatable). | **Consistent with task dependence.** Kimi K3.1 Pro again concentrated on the two visible orbit states and failed transfer. The earlier win stands. This study used no hints or allowance manipulation and cannot estimate their effect. |
| [Frontier play](three-lab-frontier-results.md) gave 12/15 wins, 8/8 on 1445 and 4/7 on 1447. [Earlier Astra modes](three-lab-frontier-interpretation.md#where-astra-standard-and-pro-diverged) tied 3/4 each. | **Same installation direction.** The broader roster explains why a simple comparison of aggregate win rates is uninformative. Looking only at standard Astra xhigh and Carbon on those seeds gives 6/8 in each panel. Their individual scores moved from 3 and 3 to 4 and 2. Astra changed version. Astra Pro was absent here. |
| [Astra effort](three-lab-frontier-paired-results.md#reasoning-effort-and-use-of-the-second-attempt) yielded five xhigh and two medium wins in six matched comparisons. All splits were at reserve negative. | **Same direction, different failure.** All three extra wins here came through primary. More reasoning cannot be assigned one stable mechanical benefit. |
| [Slow ring pair](three-lab-reserve-period-rerun-results.md#did-the-ring-result-hold-up) predicted handover success, 11/13 versus 1/46 in briefing 9. Other panels varied. | **Did not replicate.** On the same two installations, the corresponding experiment gave 4/8 correct ring answers versus 30/61 without it. Briefing, players and strategies changed. The other layout has a different ring target. |
| [Earlier orbit evidence](three-lab-orbit-pair-evidence.md) showed 18/18 correct orbit handovers in wins versus 3/11 in reserve losses. | **Association repeated, universal explanations failed.** The prediction gap persisted. The new B wins and the scarcity of compatible historical explanations for misses both change the earlier picture. |

## What is ready to say?

A player can fit the visible job very well while collecting too little evidence to choose between rules that demand different actions later. The Kimi example demonstrates the ambiguity exactly. Opus illustrates why the value of a measurement depends on which explanations remain. Sonnet gives a within-model comparison at equal total measurement count. The repeated losses, the 1447 reversals and the failure of the old ring predictor belong alongside these examples.

The current evidence supports an article about **which observations make transfer possible and how to test explanations for failure**. A causal recommendation to vary diameter, a general ranking of laboratories or a claim about deliberate falsification would require [additional controls](three-lab-benchmark-methods.md#before-making-stronger-claims).
