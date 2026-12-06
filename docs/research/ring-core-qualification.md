# Can experiments in two labs transfer to a one-shot core?

**Pilot the three-ring core with both spacings available for testing.** The launch lab cannot install rings. The ring lab can install at most two and uses its own controlled feed. Only the core combines the facility launcher with a three-ring track. On the 96 layouts where victory requires activating all three rings, perfect knowledge of the launch mechanism and every isolated-ring response yields **37.5%** correct settings with best guessing. Adding unlimited two-ring evidence from just the short or just the long spacing range raises this to **50%**. All 96 jobs have indistinguishable alternatives under each of those restrictions that require incompatible settings.

With all materials and spacings available, a finite-family oracle guarantees a win in **three experiments** when it sees the installation first. It needs **four adaptive experiments** when the installation is revealed after the labs close. A fixed list for the latter condition requires **five**. A separate player that never enumerates the candidate laws also won every target-first job by combining measurements, averaging 7.75 experiments. These are exact enumerations and constructive policies. Model performance remains unmeasured.

## What a player would do

> Stabilize the facility. Launch one marker so that it stops on the center tile and remains there through the next tick. You can fire the core once. Set the launcher and each installed ring before firing.
>
> A tick is one advance of the marker. Its speed is the number of tiles it moves toward the center on that tick. A ring activates when the marker lands exactly on its tile. A marker that passes over a ring keeps moving. An activated ring updates the speed for the next tick. Speed zero leaves the marker in place.
>
> In the launch lab, choose a material grade and a launcher setting. The track shows how far the marker moved. In the ring lab, choose the incoming speed, ring diameters and settings. You may install a single ring or a pair at an available spacing. The feeder delivers the marker onto the first ring. You see which rings activated and the speed after each activation.
>
> The core uses the same equipment rules. Each ring can respond to its incoming speed, diameter, setting, and distance from the last ring that actually activated. Earlier contacts have no other effect. When you leave the labs, your observations go with you and the labs close.

In **target-first**, the exact grade, ring positions and diameters are visible before testing. In **target-later**, the goal, allowed layouts and available experiments are known from the beginning, and the specific installation is revealed after transfer. A core inspection gives no test firing. Keep the controls, stores and distribution of jobs matched between the two conditions. The proposed text describes a fictional tile instrument. The player would receive the controls and causal scope, while the response functions and search results stay in operator materials.

## Physical cases and experimental controls

The center has a ring, so landing there and stopping there are separately testable. Positive speeds are 1, 2 or 3. A ring can also produce zero. Missing the center, stopping early, and landing on the center with a positive outgoing speed all fail. Every physically successful setting is accepted. There is no preferred setting based on a hidden tie-break.

| Core | Public geometry | Hidden installations | Commission |
|---|---|---:|---|
| One ring | Start 3–8 tiles from the center | 48 | Use the launch result as the input to the center ring. |
| Two independent rings | Run-up 2, 3 or 4, then gap 1–4 | 48 | Each ring uses the arriving speed and its own properties. |
| Two interacting rings | Same jobs as the independent case | 192 | A previous activation can change the next ring's response. |
| Three interacting rings | Run-up 3 or 6. The two ordered gaps are (1,4), (2,3), (3,2) or (4,1). | 192 | Transfer from single- and two-ring rigs to a new three-ring installation. |

The operator launch law is `1 + (setting + offset + tilt × grade) mod 3`, where the offset is 0, 1 or 2 and the tilt is −1 or +1. Grades and launcher settings run from 0 to 2. A ring's outgoing speed is `(setting + bias + slope × (incoming − 1) + diameter_gain × (size − 1) + echo) mod 4`. The setting runs from 0 to 3, size is 1 or 2, slope is −1 or +1, and bias and diameter gain are each 0 or 1. The first activated ring has zero echo. For interacting rings the next activation adds one hidden bit for gaps of 1–2 tiles and another independent bit for gaps of 3 or more. For independent rings both bits are fixed at zero. If a ring is skipped, distance is measured from the preceding activation. All installations use exact bounded arithmetic.

Each of **18 restricted racks** provides two of the three material grades and two of four possible pair spacings. Both diameters, every incoming speed and all settings are available. A trial in either lab costs one experiment. A paired rig can return two readings, or report that the second ring never activated. This is an experimental action count. The one-ring baseline supplies single-ring rigs. Both multi-ring controls allow paired rigs, including when the underlying rings are independent. A separate **fully equipped lab** provides all three material grades and all four pair spacings.

Each public job is crossed with every installation, independently of the correct settings. All are physically solvable. In the two-ring population, 60/144 jobs allow some winning setting to skip the outer ring. In the three-ring population, 96/192 allow a bypass. The remaining 96 have a six-tile run-up divisible by every launch speed. The gaps sum to five. A speed of 2 or 3 that skips the middle ring cannot then land on the center, and speed 1 lands on every tile. This gives a public, law-independent way to select a core where the full chain matters.

## Variety, guaranteed depth and repeatability

**W** counts rack × core job × hidden installation under a uniform product distribution. **S** counts distinct rooted decision trees with informative choices labelled by lab. It drops material, setting and readout names, merges equivalent choices, and keeps the branch structure and the number of compatible installations at a terminal belief. A belief is ready when one physical setting works for all compatible installations on the revealed job. Before reveal, there must be a supported setting for *each* possible job, and that setting may differ by job. Unresolved leaves are distinguished from guaranteed leaves. This definition measures experiment structure and can merge physically different missions.

The raw census includes every rack and geometry. The qualified population removes jobs with a winning bypass and, for interacting rings, requires a rack covering both spacing ranges. The filters depend only on public inventory and geometry. Target-later players are told the permitted job population. The fully equipped lab is a separate control and does not inflate the raw W.

| Raw design | W | S target-first | S target-later | Public cases without a guarantee, first / later |
|---|---:|---:|---:|---:|
| One ring | 31,104 | 6 | 1 | 0/648 · 0/18 |
| Two independent | 124,416 | 46 | 3 | 0/2,592 · 0/18 |
| Two interacting | 497,664 | 384 | 6 | 252/2,592 · 6/18 |
| Three interacting | 663,552 | 498 | 6 | 720/3,456 · 6/18 |

| Qualified design | W | S first / later | Minimum worst-case tests, first / later | Best success after ≤3 tests, first / later |
|---|---:|---:|---|---|
| One ring | 31,104 | 6 / 1 | 2–3 / 4 | 100% / 87.5% |
| Two independent | 72,576 | 36 / 3 | 2–3 / 3 | 100% / 100% |
| Two interacting | 193,536 | 138 / 4 | 2–4 / 4–5 | 94.7% / 66.4% |
| **Three interacting** | **221,184** | **216 / 4** | **3–5 / 4–5** | **77.0% / 58.9%** |
| Three interacting, fully equipped lab | 18,432 | 31 / 1 | 3 / 4 | 100% / 66.7% |

For three interacting rings on the 12 qualified restricted racks, **55 of 216 target-first structures require exactly three experiments, 108 require four, and 53 require five** in the worst case. Thus 100% require at least three, 74.5% at least four and 24.5% five. In realized worlds a minimax player actually uses at least four in **45.6%**, and five in **6.2%**. In target-later, one of four structures requires four and three require five. The realized fifth-test rate is **31.25%**. The small target-later S reflects the number of genuinely different lab decisions before the job is known. Showing a fresh core later does not give the calibration phase hundreds of distinct strategies.

For the fully equipped three-ring lab, all worlds finish calibration in exactly three tests target-first or four target-later under the selected policy. No predetermined list of four tests guarantees transfer to every possible core. Even granting complete ring information, one launcher test is insufficient. Even granting complete launch information, two fixed ring tests are insufficient. Two fixed launcher tests identify the launcher, and three fixed ring tests suffice for all jobs. The adaptive four-test result therefore measures a real benefit from choosing an experiment after seeing evidence.

The search enumerates all physical settings, keeps overlapping winning sets, and tracks the compatible launch and ring laws after each observation. It minimizes worst-case remaining tests, breaking ties by lower mean remaining tests at each belief and then fewer long endings. The capped strategy separately maximizes the number of correct worlds and can guess after handoff. Before reveal it must choose tests without access to the drawn core. The frozen census includes the exact numerators, raw and qualified stopping distributions, and a matched witness with disjoint winning settings.

## Which observations are indispensable?

All comparisons below use the same 96 mandatory three-ring jobs and 192 installations. Each oracle gets complete information of the stated kind and makes the best possible one-shot choice. “Supported” means its evidence guarantees the chosen setting on that specific job.

| Information available | Best success | Worlds with a supported win |
|---|---:|---:|
| Core geometry and grade alone | 9.0% | 0% |
| Entire launch law alone | 17.0% | 0% |
| Entire ring law alone, including both spacing effects | 33.3% | 0% |
| Launch law and all single-ring behavior | **37.5%** | **0%** |
| Also know all short-spacing behavior | **50.0%** | **0%** |
| Instead also know all long-spacing behavior | **50.0%** | **0%** |
| Both labs, all needed spacing behavior | 100% | 100% |

Diameter also carries information. With the launch law and all spacing effects supplied, restricting measurements to diameter 1 gives 59.4% correct and 18.8% supported. Diameter 2 alone gives 79.7% correct and 59.4% supported, because its readings combine two hidden contributions and can sometimes identify both.

All 96 mandatory jobs have a pair of installations that agree on *every* ring-lab experiment but need disjoint settings because their launch laws differ. They also have a pair agreeing on *every* launch-lab experiment but needing disjoint settings because their ring laws differ. Of matched pairs varying the launch law only, 36,864/46,080 have no common winner. For pairs varying the ring law only, the figure is 248,760/285,696. These checks allow every successful control combination, so the result survives alternative winning routes.

## What a win establishes

**The complete mission cannot be rehearsed in either lab. Its local transitions can be measured.** On the qualified restricted three-ring panel, 36,864/221,184 worlds (16.7%) admit a winning trajectory assembled entirely from stock of the exact target grade and tests at the actual intervening gaps. The analogous two-ring figure is 33.3%. In the fully equipped lab that coverage is 100%. This measures a specified empirical route and supplies unlimited observations.

A constructive target-first player goes further. It measures one launch, tries ring controls until the first pair yields speed one on both legs, then reuses the calibrated feeder to find the center setting that stops a speed-one marker at the other spacing. It combines the settings at the core. It knows no formula, cutoff or candidate catalogue. It won **18,432/18,432** fully equipped cases in 3–12 lab tests (mean **7.75**). Only 336 cases finished in three tests with that procedure. This is a tested strategy, not an upper bound on other empirical players. Even a different launch rule and a curved, size-dependent ring rule outside the menu transferred on all 96 jobs from measured component tables. That is positive evidence for novel application. A win alone does not establish symbolic law discovery.

**Inventory can turn discovery into an unanswerable extrapolation.** A restricted rack offering gaps 1 and 4 gives identical readouts under cutoffs at 1 and at 2. On a core with gaps 2 and 3 we found 12 winning settings under each rival, with **zero in common**. The five-test restricted guarantees presume the qualified family. A short/long boundary or a material-grade rule that is essential for fair extrapolation must either be learnable from available contrasts or described as an operating constraint. Similarly, if a third activation could add a new effect unseen in either lab, the core would be testing an unobservable condition. An extra one-position shift only on the third activation leaves every available lab transcript unchanged and invalidates every previously winning submission on a mandatory three-ring core. The locality statement in the brief rules out that ambiguity while leaving the ring response undisclosed.

## Pilot decision

1. Use the fully equipped lab and compulsory three-ring geometry first. Start with target-first and repeat the **same laws and cores** in fresh target-later sessions. Both treatments can be solved by observed component behavior. Use one ring as the short human tutorial and disclosed laws as the arithmetic/control-handling comparison.
2. Record lab setups and readouts, the last belief before handoff, whether the chosen setting was supported on the revealed core, physical stabilization and receipt submission. Compare actual tests, distinct spacings tried, first choice after an informative result, and correct-but-unsupported wins. A three-test cap for an undisclosed family would conflate a finite-catalogue oracle's speed with the information a new player can reasonably infer.
3. Use sparse racks as a separate extrapolation treatment after validating what the manual promises. With only one spacing range, a model can do everything available and still lack a guaranteed answer. The public census gives those cases their own denominator. An extra field is a later extension if these trials saturate. The current pilot already separates component transfer, experimental breadth and adaptive choice.

From the checkout, reproduce the standard-library census with:

```bash
python3 scripts/qualify_ring_core.py
```

[Enumerator](../../scripts/qualify_ring_core.py) · [Frozen census](ring-core-census.json) · [Independent tick and evidence checks](../../tests/unit/test_ring_core_qualification.py) · [Earlier cartridge transfer design](lab-core-transfer.md)

The [playable pilot and Haiku matrix](ring-core-pilot.md) implement the fully equipped comparison.
