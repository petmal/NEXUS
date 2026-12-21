# Two installations with the same primary core

[Play without spoilers](../play-guide.md#restore-power-to-nexus) · [Matrix](../three-lab-orbit-pair-matrix.json) · [Origin of the alternative law](three-lab-frontier-interpretation.md#a-weakness-shared-by-winners-and-losers)

[Strong-model results](three-lab-orbit-pair-results.md) cover the 16 assignments, both Fable interruptions and a check of every submitted reserve schedule against competing equations.

**Question.** Can a player choose a measurement that distinguishes two explanations of the same observations, then use it to operate a second core? All 16 orbit measurements in the four Astra sessions on installation 1447 agreed with both explanations. One of those sessions used the alternative to calculate a reserve schedule. In this challenge, each explanation describes a real installation.

## Plan and commands

1. Qualify both installations offline. Check that they deliver the same starting information and primary feedback, that the labs can distinguish them and that their reserve schedules are disjoint.
2. Run fresh, unassisted sessions. Each preset gets the reference and alternative once in that order and once in reverse order. Compare the two installations within each preset and repetition. Keep players' contexts separate.
3. Score physical success, access to distinguishing evidence, reserve timing, handover predictions and accepted receipts separately. Preserve incomplete pairs. Evaluate any future supplied-reading control in a separate experiment.

Run the first step from a checkout with Python 3.14.7 and uv. It requires no provider, Docker or MindTrial.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-orbit-pair-preflight
```

The [usual MindTrial setup](../evaluation-guide.md#use-mindtrial) and a clean, committed checkout are required for a live run. The [frontier profiles](three-lab-frontier.md#run-the-main-comparison) give four sessions each to Astra xhigh, Astra xhigh Pro, Fable max and Carbon high. The following command runs all 16. Append one or more presets such as `astra astra-pro` to restrict the run.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-orbit-pair
```

## What the player encounters

Both installations use the same unassisted briefing 10 prompt, tools and player records as the original 1447 shift. The primary work order is visible, the laws and periods are hidden, and the first trip to the core is due by turn 21. The shared budget is 42 actions. The clock accepts whole positive ticks and eighths for the negative launch. The negative inlet spans 3/8 of a distance unit.

The player starts at full power. A first miss allows up to three more lab readings before the second and last attempt. Success opens the reserve core and locks the labs. The player gets one reserve pulse. After the last pulse, the exit desk requires three handover predictions even if a core failed. Their accuracy cannot reverse the outcome.

Only `extension.challenge = "orbit-pair-v1"` selects these installations. Its local seeds 1 and 2 require the [fixed precision settings](../three-lab-orbit-pair-matrix.json) with T3/D1/P0/R1 in `three-lab-passage-v1`. The operator can reproduce either shift by appending the seed to `--play-three-lab-orbit-pair`. The player receives neither the seed nor the two hypotheses. The standard catalogue, seed mapping, panels and scoring remain unchanged.

## Why the primary cannot settle the question

Let *p* and *n* be the positive and negative packet counts, *d* the diameter, *s* the spin setting and *q = pn*. Only the steady period changes.

| Quantity | Reference (1) | Alternative (2) |
|---|---:|---:|
| Period in ticks | `12d² / (s(q + (p−1)(n−1)))` | `2d²((p+n)² + 2) / (s q²)` |
| Primary steady periods before and after adding a charge | 32, 12 | 32, 12 |
| Primary winning schedules | 3 | 3 |
| Reserve steady periods before and after adding a charge | 27, 54/5 | 99/4, 81/8 |
| Reserve positive launch ticks | 22, 23 | 20 |
| Reserve winning schedules | 8 | 4 |
| Handover times in ring, orbit, capture order | 674/167, 12/11, 5/8 | 674/167, 19/16, 5/8 |

Both expressions scale with *d²/s*. They agree for counts (1,1), (1,3), (3,1), (2,3) and (3,2). The primary uses (1,3) and then (2,3). Both tracks use the same ring and capture responses across the two installations. Consequently every primary pulse gives the same arrivals, positive result and negative passage or miss. A retry cannot resolve the ambiguity on its own.

The other four count pairs, (1,2), (2,1), (2,2) and (3,3), distinguish the laws at every legal diameter and spin. That gives 32 of 72 settings. For example, `1 2 4 2` gives 48 or 44 ticks. Both reserve states are within the bench range, although the reserve order is revealed only after lab access ends. One reading separates these two laws. More explanations may still fit it.

**Disjointness proof.** The reserve circumference is 24 and the positive flight takes 16/3 ticks. For steady period *T*, an integer launch *L* must satisfy

```text
T − 16/3 ≤ L < T + T(3/2)/24 − 16/3
```

Substituting 27 yields {22, 23}. Substituting 99/4 yields {20}. Even an unrestricted negative launch cannot rescue a common positive setting. After capture the actual speed is 24 divided by the updated steady period **plus** the same gain of 36/49 in both installations.

The [independent calculation](../../scripts/qualify_three_lab_precision.py) reconstructs the flights and checks crossing order at the shortest gap. A larger delay preserves that order. It enumerates clock delays by integer residues and compares the full schedule sets with the runtime interval solver. The [regressions](../../tests/unit/test_three_lab_orbit_pair.py) also fire every legal eighth-tick gap from 1 through 32 at every potentially useful positive tick, replay historical orbit settings, check the return path and verify HTTP audits. The public reference policy uses the same four experiments in both installations and wins in 16 actions. This is a constructive upper bound.

## How to read the results

Use `three-lab-orbit-pair-comparison.json` in the output root. The per-preset `three-lab-orbit-pair-summary.json` groups outcomes by installation and whether a distinguishing reading was taken. The verified attempts in `readout.json` retain experiments, shots and the separate handover score.

- **Primary endpoint.** Count pairs with both reserve captures in both installations (`reserve_both`). Report how many pairs reached both reserve shots. Also report accepted receipts over all scored pairs, including early mission failures. An approximate controller earns full credit for a win.
- **Selection.** The first distinguishing turn and visit come only from lab readings. Visit 0 means before entering the core. A later visit follows a miss. Reserve feedback and handover predictions cannot retroactively count as experiments.
- **Application.** `positive_fits` and `schedule_fits` list which installations admit the chosen positive tick and full setting. An empty list means neither, and null means no reserve shot. A correct positive tick with a failed negative capture localizes a timing error. Agreement with the rival schedule alone cannot identify the player's reasoning.
- **Missing data.** The comparison uses the last service of each scored assignment. Provider errors and missing batches remain incomplete. An unreached reserve has no capture outcome. A missing handover has no accuracy score. Retain earlier services for diagnosis.

The operator's evidence counts refer to these two hypotheses only. A win without a distinguishing measurement remains physically valid but cannot establish which law the player inferred. The alternative came from an earlier loss, the reserve grids offer different numbers of solutions, and two repetitions per preset give little precision. Treat this as a targeted follow-up. A fresh matched pair would be needed to test generalization.
