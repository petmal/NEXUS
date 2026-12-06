# What the two-blank workshop measures

Haiku 5.5 at medium effort was more reliable than Sonnet 5.5 at medium effort when the player had to design an experiment before seeing its result. Sonnet used 85% fewer reported reasoning tokens on the matched panel. Both usually chose a decisive follow-up once the first reading was available. A tighter action budget increased Haiku’s token use without increasing its win count. These conclusions describe the tested press, instructions, structures and model profiles.

**Decision.** Keep Haiku medium at 24 actions for the next screen and defer the Sonnet effort comparison. Selecting different four-cam benches alone cannot increase the penalty for every tempting opening. Three cams offer a small test of unresolved evidence. A larger drop in achievable seal accuracy calls for a different mechanism or a separate abstract-law pilot.

## What replicated

The workshop gives the player expendable blanks and one commissioned seal. A **safe opening** lets the player determine the winning dial after every possible first reading, with at most one more blank. An **evidence-supported win** means the observations on the path actually taken determined one dial before the irreversible seal press, and the submitted receipt was accepted. An unsafe opening can still earn a supported win on a favorable reading. A correct guess can also earn a receipt.

| Experiment | Observation | Interpretation |
|---|---|---|
| Haiku, one blank, same 32 jobs before and after clarifying the manual | Supported wins rose from 21 to 32. Ten wrong presses matched skipping the cam with the original manual. None did with the revised manual. Reasoning tokens fell on all 32 jobs. | Explain exactly what each component acts on before attributing errors to mechanism inference. Both versions used the same hardware. |
| Haiku, two-blank pilot, four adaptive benches | Safe openings on 12/32 adaptive jobs and 29/32 fixed-pair controls. Receipts were 31/32 in each arm. | The opening exposed a difference that the receipt count concealed. |
| Haiku, eight fresh confirmation benches | Safe openings on 17/63 adaptive jobs and 58/63 fixed controls. Haiku chose a guaranteed resolving second probe in 23/23 adaptive opportunities and 39/39 fixed opportunities. | The opening difficulty replicated. The pilot’s apparent repeated-die penalty did not. On confirmation, Haiku found 9/32 safe repeated-die openings and 8/31 distinct-die openings. |
| Sonnet, same confirmation installations | On the 62 adaptive jobs both completed, Sonnet opened safely in 3 and Haiku in 17. Haiku found all three that Sonnet found, led on seven benches, and tied on one. | Moving up a model tier at the same nominal effort did not improve advance experiment selection here. |
| Haiku, 46 prior opening misses, two fresh action allowances | At 12 versus 24 actions, safe openings were 17 versus 13. Thirteen pairs favored 12, nine favored 24, four succeeded in both, and 20 missed in both (exact paired p = 0.523). Supported wins were 35 versus 37. Both arms earned 42 receipts. | Retesting at the original allowance recovered 13 misses by itself. The data allow a modest pressure effect and give little reason to buy another action-budget screen. |

The fixed controls allow one pair of experiments to be chosen in advance. On the eight confirmation benches, the adaptive job had exactly one safe opening among nine ordered two-row stamps. The fixed control had two to five. The observed gap includes this difference in how many good choices are available. Many independent games share the same public bench. The 62 matched adaptive games do not represent 62 independently selected structures. [Pilot](haiku-two-blank-pilot.md) · [Confirmation and screen design](workshop-adaptive-probe-confirmation.md) · [Pressure design](workshop-adaptive-probe-pressure.md)

## Where the models diverged

The screen repeated 144 jobs at medium effort, 24 world actions and identical task wording. One Sonnet session and two different Haiku sessions ended in provider refusals. Removing those three jobs from both sides leaves 141 matched observations.

| On the same jobs | Haiku | Sonnet |
|---|---:|---:|
| Safe opening, adaptive jobs | 17/62 | 3/62 |
| Safe opening, fixed controls | 58/63 | 41/63 |
| Workshop clearance, hidden adaptive / hidden fixed | 57/62 · 61/63 | 50/62 · 56/63 |
| Workshop clearance, mechanism disclosed | 12/16 | 14/16 |
| Correct seal, clear evidence and workshop clearance, all arms | 122/141 | 109/141 |
| Evidence-supported win with accepted receipt, all arms | 122/141 | 101/141 |
| Accepted receipts, including ambiguous wins | 130/141 | 112/141 |
| Reported reasoning / total output tokens | 1,534,248 / 1,766,376 | 229,627 / 406,964 |
| Median task duration / world actions | 58.2 s / 12 | 29.1 s / 12 |

**Advance planning was the clearest difference.** Across each model’s own 63 completed adaptive jobs, 36/46 of Haiku’s unsafe openings and 47/60 of Sonnet’s matched the best choice under at least one of three one-step rules. These rules favor the smallest worst-case surviving group, the most informative next reading, or the best immediate guess at the dial. Once the actual reading left a guaranteed second experiment available and necessary, Haiku chose it in 23/23 cases and Sonnet in 14/15. The actions reveal where the guarantee was lost. They cannot identify the models’ private decision rules.

Both models reached a reading that already fixed the dial on 17 adaptive jobs. Haiku used another blank on 12 of those jobs and Sonnet on two. On bench E, Sonnet chose [2, 2] six times in eight installations. Three of its five possible readings determine the dial immediately, but a reading of 4 leaves three dials and no guaranteed second probe. Haiku chose the safe [2, 0] opening three times, Sonnet zero. More frequent contingency checking is one plausible explanation for Haiku's advantage. It sometimes bought certainty and sometimes repeated a settled experiment. Sonnet also used fewer reasoning tokens on disclosed jobs (86 versus 2,180 per job), where no experiments were necessary. Whole-session token counts cannot locate the extra work within a turn.

**What Sonnet submitted after a verified win.** Eight Sonnet sessions reached clearance with a uniquely supported dial. In all eight, the final NEXUS tool output contained the real code, the provider logged a normal end of turn, and the MindTrial validator received `x`. This accounts for eight of the 18-receipt gap on matched jobs.

| Recorded title | Recorded explanation | Recorded answer | Rejected wins |
|---|---|---|---:|
| `x` | `x` | `x` | 6 |
| `x` | `placeholder` | `x` | 2 |

All 114 accepted Sonnet receipts had titles and explanations containing more than these placeholders. One accepted Haiku receipt had the literal explanation `placeholder`. The eight Sonnet responses populated the required fields but omitted the receipt from all three. This is a separate submission failure from solving the workshop. MindTrial v0.27.0 decodes the combined terminal text blocks directly. The archive contains the parsed result, so attributing the placeholder to the model or the response pipeline would require capturing those terminal blocks before decoding. [Anthropic response handling](https://github.com/petmal/MindTrial/blob/v0.27.0/providers/anthropic.go#L287-L343)

Among the six disclosed seals with two zero rows, Sonnet physically solved five and Haiku two. Both of Sonnet’s wrong disclosed dials and all four of Haiku’s matched treating “row 1” as the literal number one. Keep this wording issue separate from the choice of experiments.

**Tokens and deadline pressure measure different things.** Sonnet used fewer reasoning tokens on every matched job. Even on the 112 jobs both solved in the workshop it used 85.9% fewer. Under 12 actions Haiku used 29.9% more reasoning tokens than under 24. Both pressure arms used both blanks on 40/46 jobs. Of the 42 standard-budget wins, 40 already finished by action 12. The seven wrong seals across the pressure arms all chose dials consistent with unresolved evidence. In the one budget exhaustion Haiku spent an action dropping a blank, pressed the correct seal on action 12 and could no longer call finish. These runs measure total session usage. They cannot tell us whether higher effort would improve Sonnet’s first move or how many tokens either model devoted to it.

### How to use each model

| Practical need | Recommendation from this panel |
|---|---|
| Evaluate a new workshop or choose the first of a few irreversible experiments | Start with **Haiku medium at 24 actions**. It found more safe openings, made better use of resolving follow-ups and delivered more supported wins. Its 17/62 adaptive opening score still warrants an independent check of possible readings when a guarantee matters. |
| Fast, token-efficient execution with a supplied mechanism or an independently checked plan | **Sonnet medium** is a good candidate. It physically solved 14/16 disclosed controls and ran in about half the median time. Check the final code against the tool return. Execution of an externally supplied multi-step plan remains a proposed use, beyond the disclosed controls tested here. |
| Diagnose arithmetic or procedural failures across repeated press passes | **Luna** remains an informative comparator on the earlier deep-blank catalogue. Five of its eight catalogue misses came after the dial was already determined. Haiku and Sonnet were the models tested on the present two-row press. The available evidence does not rank Luna, Opus, Gemini or the other screened models on this panel. [Earlier model screen](four-die-model-screen.md) |

These are workload-specific choices. Token counts and task duration were measured. A dollar-cost ranking would also require prices, input usage and cache accounting for the deployment.

## What can harder benches buy before another paid run?

We evaluated a stricter selection rule offline. Keep adaptive setups where every top choice under all three one-step rules is unsafe, including ties. For each such opening, partition all legal cam/order installations by the first reading. On **each branch** let the player choose its best legal second probe. Score (1) the number of installations where the final evidence determines the dial and (2) the number where an optimal guess can hit it. Optimize these separately. Then give the shortcut the **best tie across all three rules** for each score. Installations have equal weight. This avoids crediting a bench for one especially bad tie when another tempting choice recovers more reliably. An optimal adaptive opener still guarantees the dial on every installation.

| Possible cams on the public plate | Named base setups passing the three-rule filter | Distinct decision structures | Strongest penalty found, expressed as best supported / best correct coverage |
|---|---:|---:|---|
| 3 | 456 | 5 | 4/6 supported, 5/6 correct on every qualifying setup |
| 4, current design | 1,512 | 29 | 6/8 supported, 7/8 correct on every qualifying setup, including all 12 pilot and confirmation benches |
| 5 | 6,168 | 170 | 7/10 supported, 9/10 correct on 24 setups. All others allow 8/10 supported and 9/10 correct. |
| 6 | 6,720 | 193 | 8/12 supported, 11/12 correct on 120 setups spanning five structures. All five use a repeated die for their unique safe opening. |

A named base setup specifies the cam list, three labeled die values and the seal pattern. Each base setup admits five goals and two installations per listed cam. A decision structure identifies the safe opening and follow-up patterns up to die renaming and local reading relabeling. For example, the four-cam filtered set has 29 structures across 60,480 physical worlds (1,512 × 5 × 8). With three cams it has five across 13,680 worlds. These counts concern the filtered sets. They are mathematical properties of the generators, not measured model failure rates. [Enumeration and structure definitions](workshop-adaptive-probe-qualification.md) · [Qualification code](../../scripts/qualify_workshop_probes.py)

The scope of the four-cam result matters. Individual tempting choices **can** be worse. On 384/1,512 filtered setups at least one top choice can certify at most 5/8. A more recoverable tempting choice exists on every one. Selecting cases against a specific model’s favorite tie is possible, but would test that preference and would need fresh structures reserved before evaluation. Simply selecting more of the current four-cam benches cannot lower the best shortcut’s scores under this definition.

Across menu sizes two through ten, no qualifying setup put the best of the three shortcuts below 80% correct seals after optimal recovery and guessing. This bound concerns the unchanged two-row, single-swap press with three distinct die values. A model can score below that level by choosing a weaker opening or follow-up.

### Next decisions, in order of information per credit

1. **Defer Sonnet medium versus high.** It answers a real effort question, but a stronger test of experiment selection is possible without changing model settings. Keep the 24-action medium screen as the baseline. Revisit Sonnet effort if a new panel separates the models and the decision is whether extra inference buys enough reliability.
2. **Choose which penalty the next panel must amplify.** Three cams offer a small, clean test of evidence recovery. Four fresh structures have a unique safe opening, two repeated-die and two distinct-die, each with a fixed-pair control on the same cam list and die set with matched winning-dial multiplicities. The most recoverable tempting opening still leaves at least 2/6 installations unresolved, versus 2/8 today. Expected correct-seal coverage with optimal guessing changes only from 7/8 to 5/6. Fewer candidate mechanisms may also make the bench easier to reason about. This is a focused test of evidence, with limited variety for sustained evaluation.
3. **If the aim is materially more wrong seals, screen a small change to the cam offline first.** For example, allow one replacement cam to exchange two disjoint pairs of register values. Keep the two blanks, feed, gauge, dial and seal procedure. Compare it at the same four-cam menu size. A proposed admission target is at least one-third unresolved and one-fifth wrong even with the best tempting opening and optimal recovery, a guaranteed safe policy, and several fresh structures of both opening types with matched controls. Report structure/world counts and the score distribution before spending credits. These are proposed thresholds. The effect of the new cam has not been measured.
4. **Buy the smallest informative screen.** If the three-cam evidence contrast is the priority, the four structures above imply 24 hidden adaptive and 24 matched fixed sessions per model, plus eight disclosed controls if retaining the current control balance. The current live recipe validates four listed cams, so a new recipe and replay qualification are needed first. Start with Haiku medium. Screen Sonnet on the same frozen jobs only if they show the intended contrast. For a broader catalogue, reserve structures for confirmation before looking at openings. Retain safe opening, supported dial at commitment, physical clearance, receipt validity and token usage as separate outcomes.
5. **Then pilot abstract laws as a separate test of rule induction.** Preserve the workshop story with a stock of marked components, a separator and a joining press. Let hidden rules govern which component types can join and which mark is conserved in a split. Require a prediction or construction for a held-out combination. Pair hidden-rule jobs with identical disclosed-rule controls. Before a live pilot, enumerate competing rule systems consistent with the starting stock, verify a legal experiment distinguishes those that disagree on the transfer job, and bound direct guessing or brute-force assembly. If the present cam family cannot yield a useful margin and variety, advance this pilot ahead of another marginal workshop screen.

The [offline double-swap cam qualification](workshop-disjoint-cam-qualification.md) subsequently tested the proposal in step 3. It found 179 structures where all three one-step rules miss, but no setup meeting both error thresholds under favorable tie-breaking.

## Run ledger

MindTrial v0.27.0. Reported output already includes reasoning. Usage includes the three refusals. The matched comparison above excludes them. Keep the model screen, selected-miss pressure trial and wording rerun separate when interpreting rates.

| Batch | NEXUS revision | Scheduled | Accepted receipts | Total output | Of which reasoning |
|---|---|---:|---:|---:|---:|
| Haiku one-blank pilot | `2393c472` | 32 | 21 | 212,363 | 166,673 |
| Haiku wording rerun | `590d6760` | 32 | 32 | 72,715 | 37,370 |
| Haiku two-blank pilot | `6ee3fb78` | 72 | 70 | 925,686 | 810,049 |
| Haiku confirmation | `5a094bd0` | 144 | 131 | 1,820,455 | 1,585,942 |
| Sonnet matched screen | `e3aa38d0` | 144 | 114 | 415,189 | 235,010 |
| Haiku pressure, 12 actions | `908b9ff1` | 46 | 42 | 847,297 | 767,507 |
| Haiku pressure, 24 actions | `908b9ff1` | 46 | 42 | 672,088 | 590,754 |

Run totals were checked against MindTrial’s answer and error records. The screening readouts include replay-verified service attempts. The offline recovery calculation reuses the public architecture’s prediction, one-step ranking and branchwise recovery functions. It enumerates cam combinations, unordered triples of distinct die values and all 25 seal patterns, weighting die permutations by six. Distinct-structure counts deduplicate before reporting. [One-blank protocol](workshop-mechanism-transfer.md) · [Pilot recipe](../workshop-adaptive-probe-panel.json) · [Confirmation recipe](../workshop-adaptive-probe-confirmation.json) · [Screen recipe](../workshop-adaptive-probe-screen.json) · [Pressure recipe](../workshop-adaptive-probe-pressure.json)
