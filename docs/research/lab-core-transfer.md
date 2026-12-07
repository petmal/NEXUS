# Can lab experiments teach a rule that transfers to an unfamiliar core?

**Build a small Haiku pilot on the 72-law design with two range checks.** It has 604 distinct experimental structures across 3,131,136 worlds. Every bench requires at least three lab experiments for guaranteed transfer to an unseen core job. The best two-experiment strategy gets 51.0% of final batches right when allowed to guess. Skipping the lab gives 9.1%. These are exact offline results.

The original two-rule analogy makes a short human introduction. An intermediate family of 18 laws isolates cross-meter interaction and reveals two risks. A player with the finite catalogue can identify the installation with one freely composed batch. And rival functions give identical readings throughout the original lab while disagreeing on the core stock. The range checks address the second issue for an explicitly tested family. Factory-sealed loads address the first. The 72-law design tests transfer more directly than adaptive experiment ordering.

## The job as the player would encounter it

> Stabilize the facility core. After you leave the calibration lab, you will see two new materials at the core. Load between 1 and 64 units in each socket, in whole units. You have one firing. It must give a zero reading using the smallest total number of units that will do so.
>
> Each material has two meter readings, A and B. In the lab, a test load is a sealed cartridge. Its label gives the two materials, their meter readings, their sockets, and the number of units in each socket. Firing it shows one signed number on the panel. You may test the available cartridges in any order and keep their readings.
>
> The lab and the core use the same response rule. When you transfer to the core, the lab closes. You can read both meters on each new material before choosing the two counts. The core panel first reports its reading when you fire.

The original bench has five factory-prepared loads. The recommended version adds two range-check cartridges, available from the start. Repeating a reading is harmless and supplies the same evidence. A common calibration record gives +1 for two units of standard stock in the left socket and one in the right, and +2 for three against one. The standard reads (1,1). The same record, controls, stock labels and batch limits apply under every law. A limit of 64 units per socket accommodates all the primary trials and the range checks. No target inventory, candidate menu, seed, hidden function, apparatus analogy or law-specific worked example appears in the brief. Stock becomes available only at handoff. This is a proposed presentation and has not been playtested.

## What was qualified

The operator model assigns each material a positive response `h(A,B)`. For counts `n,m`, both stations display `n h(left) − m h(right)`. The smallest stabilizing batch is unique. For strengths 5 and 4, for example, it is four units on the left and five on the right. The batch-combination rule stays common across this qualification. Discovery varies the relation between the two measured properties and material response. A correct submission alone cannot establish which representation a player used.

* **Two rules.** The material response is either B or A × B. These are the simple competing explanations from the original proposal.
* **Extended family.** Put `u=A−1`, `v=B−1`. The normalized response is `1 + a u + b v + c u(u−1)/2 + d v(v−1)/2 + e uv`. Choose `(a,c)` from (0,0), (1,0), (1,1), `(b,d)` from (1,0), (2,0), (1,1), and `e` from 0 or 1. The 18 laws include flat, linear and curved meter effects, and interactions in which changing A alters the effect of B.
* **Public stock.** Lab meters range from 1 to 3. Twelve possible labelled cartridges comprise eight comparisons against the standard and four between other materials. The script lists their contents literally. Every five-cartridge subset is a bench, giving 792. Each core material has at least one reading of 4 or 5. Sixteen materials give 240 ordered pairs of different materials. Each bench crosses independently with every law and every core job. Socket order counts as a physical setup. Stock renaming adds no worlds. The census weights each resulting world equally.

**S/W** counts distinct lab decision structures over physical worlds (benches × laws × core jobs). At lab time the core job is hidden, so a guaranteed policy must be ready for *any* of the 240 jobs. Every pair of laws differs on some job. Each decision tree keeps the different informative actions and their outcome branches, including leaf multiplicities for unresolved laws. Equivalent actions collapse, and card names, raw reading labels and law names drop out. S therefore measures experimental structure before handoff. Different target arithmetic under the same lab tree contributes to W. A second, coarser count keeps just one selected optimal strategy tree per solvable bench.

## Variety and required experiments

| Population | S / W | Worst case 1 | 2 | 3 | 4 | No guarantee | Distinct selected optimal strategy trees |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two rules, all benches | 1 / 380,160 | 1 | 0 | 0 | 0 | 0 | 1 |
| Extended, all benches | 792 / 3,421,440 | 0 | 461 | 316 | 1 | 14 | 23 |
| Extended, five independent measurements | **604 / 2,609,280** | 0 | 360 | 243 | 1 | 0 | 23 |
| Independent measurements and worst-case depth ≥3 | **244 / 1,054,080** | 0 | 0 | 243 | 1 | 0 | 20 |

Depth columns count structures. In the last three rows each bench has a distinct full decision tree. On the 604 benches, 100% of structures require at least two experiments for certainty, 40.4% at least three, and 0.17% four. In actual play, **9.3%** of bench/law pairs reach the third test under the selected minimax policy. Selecting the 244 deeper benches raises this to **23.1%** (1,015/4,392), including two cases that use all four. Each decision minimizes worst-case remaining depth, then mean remaining tests, then long endings within the tied choices. The coarser count selects a canonical tree among remaining ties. These are installation-identification depths for the finite menu. They are distinct from the five independent readings used to fit an unrestricted normalized quadratic surface.

Five independent measurements means the linear system for the five coefficients has full rank. No qualification step selects benches by secret law or future job. The other 188 benches include 174 that identify the finite catalogue but lack full rank, and 14 that cannot guarantee transfer even within the catalogue. For an example of the latter, a rack with all five standard comparisons at A=1 or 2 supplies no information about curvature along A. Some of its candidate laws require different core batches.

## Shortcut audit

Correct one-shot batches under uniform draws. For capped experiments, the oracle chooses each experiment while the target is hidden and may use all surviving hypotheses to make the best target-specific guess after handoff. The last two columns share the same distribution of laws and targets.

| Strategy | 604 independent benches | 244 deeper independent benches |
|---|---:|---:|
| Best guess from both core meters, no experiment | 14.2% | 14.2% |
| Always apply the best single catalogue law | 10.3% | 10.3% |
| Know the true law, see only core meter A | 14.5% | 14.5% |
| Know the true law, see only core meter B | 28.1% | 28.1% |
| Copy the nearest lab material's true response for each core material | 8.8% | 8.8% |
| Best one lab experiment and final guess | 51.0% | 44.0% |
| Best two adaptive lab experiments and final guess | 95.5% | 88.8% |
| All five readings, with the finite family known | 100% | 100% |

The one-meter oracles know both labelled socket roles and the stock distribution. They choose the modal correct answer for each pair of visible values. Nearest-stock copying receives the true response at every lab point and clamps each out-of-range core reading to 3. It is one specific empirical predictor. The 88.8% two-test result is a reason to score evidential support separately even on the deeper benches.

**Freedom to assemble arbitrary lab loads changes the result.** Twelve units of stock (3,1) against one unit of (3,3) produce 18 distinct readings under the 18 laws. A player holding the catalogue can identify the installation in one test and win all 240 jobs. In fact, three units of (3,3) against two of (1,3) already give 18 distinct readings. With at most one unit per socket the maximum is 10, and with at most two it is 15. A three-unit capacity is enough for one-test identification. The sealed loads are part of the experimental treatment. A research question about freely designed experiments needs a new qualification under the actual permitted actions.

## Does calibration change a new prediction?

* **Same target, different law.** All 240 jobs admit rival laws that require different batches. Across all pairs of different laws on identical core stock, the answer changes in 35,458/36,720 comparisons (96.6%).
* **Same law, different target.** Changing the ordered core job changes the correct batch in 502,975/516,240 within-law job pairs (97.4%). This includes socket reversals.
* **Same individual meter effects, different interaction.** Matched laws with identical single-axis calibration readings and different mixed terms disagree on 2,014/2,160 core decisions (93.2%). As a concrete pair, `A+B−1` and `A×B` agree whenever either meter is 1. One unit at (2,2) against one standard gives +2 or +3. At the core, stock (4,2) against (1,4) then requires **(4,5)** or **(1,2)**. Keeping the product law and changing the right material to (1,5) gives **(5,8)**. These examples belong in operator materials.

The full-rank route works without enumerating the 18 laws. Subtract the known reference contribution from each reading, solve the five independent equations in exact rational arithmetic, and evaluate the response on the two new materials. The census checked every new material under every registered law on every full-rank bench. It also checked a law with coefficients (2,2,1,1,−1), whose interaction has the opposite sign and is absent from the catalogue. This route presumes a response surface of total degree at most two. A linear combination of the raw lab readings that yields the same held-out predictions is an equally valid solution.

## How far can the law be inferred?

With five measurements for five unknown coefficients, a full-rank fit has no independent residual for checking the assumed function family. For any base law, add `choose(A−1,3)` to its response. This rival agrees on every available lab material and thus on every possible batch made from them. It changes **3,774/4,320** core answers (87.4%). Choosing the simpler extrapolation can be reasonable. The calibration data alone cannot distinguish that choice from its rival.

A second exact comparison tested a repair. Allow both meters to have independent zero-or-one cubic corrections, giving four extensions of each base law. Keep 72 ordered jobs where *each* core material has a meter reading of 5. Offer two additional sealed calibration loads, one unit of (4,1) or (1,4) against the standard. Neither stock can appear in these core jobs. Give the solver the base law so the comparison isolates evidence for the extensions.

| Available range checks | Correct out of 5,184 law/job worlds | Accuracy |
|---|---:|---:|
| Original lab only | 1,632 | 31.5% |
| (4,1) only | 2,886 | 55.7% |
| (1,4) only | 2,808 | 54.2% |
| Both | 5,184 | **100%** |

The two residuals directly recover the two corrections. On a full-rank bench the original five readings can supply the base law: both corrections are zero throughout the original lab. This gives a constructive seven-reading guarantee for this expanded family. An independent test recovers the rule from seven raw displays and fires the correct minimum batch on all 5,184 law/job combinations on a representative bench. The table isolates the range checks. The next census measures the full task with the base law hidden. A fourth-order correction that vanishes at readings 1 through 4 would again be invisible. Any guarantee therefore has a stated operating family. A fair disclosed control can give a neutral mathematical operating envelope while leaving the actual rule hidden. An unrestricted discovery arm should report transfer success and support against specified rivals separately.

## The complete 72-law handoff

The player may use the original five cartridges and the two range checks in any order. The hidden world independently selects one of 18 base laws, two extension bits, and one of 72 level-5 core jobs. The 604 benches admitted by the original full-rank test are crossed with all of them.

| Population | S / W | Worst case 3 tests | Worst case 4 tests | Actually reach 4 | Selected optimal strategy trees |
|---|---:|---:|---:|---:|---:|
| All qualified benches | **604 / 3,131,136** | 599 | 5 | 120/43,488 (0.28%) | 7 |
| Benches with worst-case depth 4 | 5 / 25,920 | 0 | 5 | 120/360 (33.3%) | 1 |

**Three tests are unavoidable before handoff for certainty about every possible job.** Skip either range check and its extension bit can still change. Use only the two checks and both materials lie on the single-meter axes, where the interaction is invisible. Both checks and at least one mixed-material measurement are necessary in every world. A fixed plan achieves the optimal worst-case depth on every bench. This design gives consistent experimental depth with limited variety in optimal procedures. The five depth-four benches share one optimal strategy shape.

| Strategy, all 604 benches | One-shot success |
|---|---:|
| Best guess given the core stock, no lab | 9.1% |
| Know the true law, see only meter A / only meter B at the core | 29.3% / 37.6% |
| Copy nearest lab strengths, including the two range-check materials | 4.6% |
| Best one sealed experiment, then guess | 19.7% |
| Best two adaptive sealed experiments, then guess | 51.0% |
| Guaranteed lab strategy | 100% |

The nearest-stock rule uses Manhattan distance and breaks ties by meter order. Keeping core stock fixed and changing the law changes the correct batch in 180,052/184,032 comparisons (97.8%). Keeping the law fixed and changing the job changes it in 180,085/184,032 (97.9%). All 72 jobs have rival laws with different correct submissions. The two range assays can be reused as intervention controls with fresh core stock.

Under freely adjustable lab loads a player with the catalogue can reach 55.7% with one measurement and **100% with a fixed pair**. Three units of (3,3) against two of (1,3) identify the base law. Then two units of (4,1) against one of (1,4) encode both extension bits in the residual. No single two-material measurement resolves all 72 laws: it must include both range-check materials to observe both bits, and that pairing loses the interaction. This is a measured consequence of the available actions.

## Implementation decision

Build the first pilot around a **calibration lab with labelled sealed loads** and a **single-shot core**. Keep the two-rule version for a short human playthrough. For Haiku medium, draw a small matched panel from the 604 range-checked benches, sampling multiple optimal strategy shapes. The 244 deeper benches of the intermediate 18-law study are available for a separate comparison with the range checks removed. Cross rival laws with the same core stock and the same law with fresh stock. Include at least one precommitted held-out law and a disclosed-law arithmetic control. Use both range checks and reserve level-5 stock for the core. Freeze the evaluation laws and jobs before live runs. Report receipts, physically correct batches, support for the submitted batch under every law compatible with the readings, and success on paired interventions. Blind guessing, model indifference to one meter, and finite-menu recognition then have distinguishable signatures. No model sessions were run for this qualification.

Keep the response function, material meter schema, stock and available test loads, and common chamber readout separate. The qualification planner consumes observation partitions and held-out answers. A new trusted response function can use different mathematics without changing that planner. Adding a meter also requires new stock, a projection audit for that meter and new held-out jobs. A change to how batches combine requires a revised chamber and corresponding evidence at both stations. Keep mathematical assumptions, candidate laws, panel selection and seed labels in operator materials. Check the final served text and the irreversible handoff with a human before spending credits.

Reproduce the exact integer counts from the feature checkout:

```bash
python3 scripts/qualify_lab_core.py
```

[Enumerator](../../scripts/qualify_lab_core.py) · [Frozen census](lab-core-census.json) · [Independent physical and decision-depth checks](../../tests/unit/test_lab_core_qualification.py)
