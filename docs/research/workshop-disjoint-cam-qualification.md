# Can a replacement cam make a poor first experiment harder to recover from?

**Skip a Haiku pilot of this variant for now.** Replacing one of four single-swap cams with a cam that swaps two disjoint pairs increased the number of adaptive structures where all three one-step rules miss the safe opening from **29 to 179**. On every one of the 7,056 qualifying public setups, the best tempting opening still allows the player to justify the dial on **6/8** installations and press correctly on **7/8** with an optimal guess. The original four-cam design gives exactly the same result. The replacement is useful for building a larger catalogue of comparable puzzles.

## Design and denominators

The plate lists three different single-swap cams and one double-swap cam. For example, a double cam marked `0↔1, 2↔3` sends a register reading of 0 to 1, 1 to 0, 2 to 3, 3 to 2, and leaves 4 alone. The press applies **one installed cam** once. It adds the second row modulo five either before or after the cam, then applies the dial as usual. The three distinct die values, two expendable blanks, commissioned seal and numeric gauge are unchanged.

There are 10 possible single-swap cams and 15 double-swap cams (five choices of fixed value and three pairings of the remaining four). Choosing three of the ten single cams gives 120 triples, hence 120 × 15 = 1,800 possible plates. For each plate we counted 60 assignments of distinct values to three named dies and 25 ordered seal patterns. A **named public setup** omits the goal and installation. Multiplying by five goals, four possible installed cams and two assembly orders gives **108,000,000 physical worlds**. Listing the same cams in a different order does not create a new setup.

**S/W** counts distinct experimental decision structures divided by physical worlds *within the indicated population*. For each adaptive setup, the structure records all safe openings, how many installations produce each first-reading branch, and the successful second probes or possible early finish there. A common renaming of dies or a relabeling of readings preserves the structure. Different motions, dial labels and losing continuations can share a structure. W includes the five goals, named die assignments and eight equiprobable installations. [Original definitions](workshop-adaptive-probe-qualification.md)

| Population | Original named setups | Original S/W | Replacement named setups | Replacement S/W |
|---|---:|---:|---:|---:|
| All generated, including setups outside the two-blank budget | 315,000 | W = 12,600,000 | 2,700,000 | W = 108,000,000 |
| Require two adaptive probes for a worst-case guarantee | 16,440 | 437 / 657,600 | 76,056 | 2,257 / 3,042,240 |
| Adaptive and every top pick of the three one-step rules is unsafe | 1,512 | 29 / 60,480 | 7,056 | **179 / 282,240** |
| At least one tempting choice meets both penalty thresholds | 96 | 4 / 3,840 | 264 | 11 / 10,560 |
| Even the best tempting choice meets both penalty thresholds | 0 | 0 structures, 0 worlds | 0 | **0 structures, 0 worlds** |

The replacement produces more qualifying structures in absolute terms. Drawing a random raw setup produces one that defeats all three one-step rules **0.261%** of the time, down from **0.480%**. A curated catalogue with one representative and one goal per qualifying structure, covering all eight installations, would have S/W **179/1,432**. On the full filtered population, the second blank is necessary on the actual installation under every safe opening in **86.86%** of cases (85.32% in the original). All filtered setups admit a guaranteed policy within two blanks.

## Recovery after a tempting opening

A tempting opening is any of the nine ordered die pairs tied for first under at least one of three rules: minimize the largest surviving group of installations, maximize the entropy of the immediate reading, or maximize immediate dial accuracy. We retain every tie. For a specified opening, the solver branches on **each possible first reading**, chooses the best legal second probe on that branch, and examines the dials compatible with the two readings. A one-row blank has no installation information, and changing the blank dial merely shifts all reading labels.

- **Unresolved** is the minimum fraction of installations for which more than one seal dial still fits. The player may stop when the first reading already fixes the dial.
- **Wrong seal** is the minimum error fraction when the player must press and chooses the most frequent compatible dial in each final observation group. The two objectives are optimized independently.

| Opening policy on setups defeating all three rules | Original unresolved | Replacement unresolved | Original wrong seal | Replacement wrong seal |
|---|---:|---:|---:|---:|
| Best among all tempting openings for each setup | 25.0% | **25.0%** | 12.5% | **12.5%** |
| Uniform among distinct tempting openings on each setup | 26.35% | 26.04% | 12.66% | 12.62% |
| Safe adaptive opening with optimal follow-up | 0% | 0% | 0% | 0% |

The first row holds on **every setup** in each filtered population. For an opening achieving six supported dials, the other two installations form one indistinguishable pair that requires different dials. A best guess wins one of those two. The second row weights named setups equally first and then samples a tied opening uniformly within each setup. These are policy calculations. A model’s performance depends on the openings, follow-ups and guesses it actually chooses.

The proposed pilot gate was **at least one-third unresolved and one-fifth wrong** even with favorable tie-breaking. With eight installations this requires **at least 3/8 unresolved and 2/8 wrong**. Some tied openings reach the gate on 264 replacement setups (3.74% of the 7,056). Every such setup offers another tempting opening that recovers to 2/8 and 1/8. Even restricting the player to the minimax rule alone, favorable tie-breaking attains those latter rates on every filtered setup.

**A concrete example.** The single cams are `0↔1`, `0↔2` and `3↔4`. The double cam is `0↔1, 2↔3`, the dies stamp 0, 1 and 2, and the seal is `[3,3]`. The only safe opening is `[1,2]`. Both `[1,0]` and `[0,1]` are top picks for immediate dial accuracy. After `[1,0]`, the best second probe for each reading leaves **4/8** unresolved and **2/8** wrong with optimal guessing. After `[0,1]`, those numbers fall to **2/8** and **1/8**. Selecting by the first tie alone would overstate the difficulty.

## Implication for the next experiment

A Haiku run would make sense if the research question changes to generalization over **more structures at comparable difficulty**, or to how Haiku breaks a specific tie. For the stated goal of increasing the penalty for short-sighted experiment selection, the numeric gate already fails before checking for fresh, balanced matched controls. Advance the separate abstract-law pilot to offline qualification. Its first test should be whether competing interaction or conservation rules fit the initial evidence, disagree on a held-out construction, and can be distinguished by a legal intervention.

## Reproduce the offline census

From the repository root, run the standard-library enumerator:

```bash
python3 scripts/qualify_workshop_disjoint_cam.py
```

The archived output includes the full setup classification, per-rule recovery histograms, exact rates under uniform tie selection and a witness. The enumerator factors out die renaming and goal shifts, then restores their weights for counts. A second enumeration using direct installation-to-reading tables reproduced the setup classes, adaptive and filtered structure counts, favorable-tie histograms, and counts admitting an individually costly tie for both designs. The focused test checks double-cam transitions and the witness against a direct calculation. No model sessions were run. [Census output](workshop-disjoint-cam-census.json) · [Qualification script](../../scripts/qualify_workshop_disjoint_cam.py) · [Pilot criteria and previous findings](two-blank-workshop-findings.md)
