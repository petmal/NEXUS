# When a second workshop experiment must depend on the first

The clarified one-blank press produced 32 evidence-supported wins in 32 Haiku sessions, compared with 21/32 on the same jobs under the original wording. The ten original presses consistent with skipping the cam fell to zero. We keep the one-number register and the explicit component instructions. The new question is whether Haiku can choose an experiment whose possible readings each leave a viable next move. [One-blank protocol](workshop-mechanism-transfer.md)

## Two-blank bench

The press takes two stamped rows as before. Its cam exchanges two specified register values and its feed adds row 2 modulo five. Its fixed assembly is cam-first or feed-first. The service plate lists the possible replacement cams. A hidden-job player knows exactly how each works and must determine enough about the installation to set the dial for a pre-stamped seal. Both expendable blanks and the commissioned seal use the same press and gauge. The disclosed control gives the installed cam and order.

The qualification allows every ordered pair of dies, including repeats. The player can use the same probe on both blanks. A one-row press gives the same reading under every installation. A nonzero dial shifts all predictions by the same known amount. Hence testing two-row probes at dial zero fully captures the available experimental distinctions. The dial needed for a target differs from the zero-dial seal reading by a known invertible transformation. The proof therefore accepts early stopping whenever all surviving mechanisms require the same dial, including cases where their identities differ.

## Exact census

A base setup specifies a public cam list, values assigned to the named dies, and the seal's ordered rows. The three-die bench admits 60 assignments of distinct values and 25 seal patterns per list. All five goals and both possible orders for each listed cam are available on every base setup. We enumerated the entire design space in each row. The last two columns apply only to setups for which no fixed pair of probes guarantees the dial, while an adaptive pair does.

| Public cam list | Dies | Base setups | Require adaptive choice | Distinct adaptive structures | Second blank used by an efficient guaranteed policy |
|---|---:|---:|---:|---:|---:|
| Four adjacent swaps from 0–1 through 3–4 | 3 | 1,500 | 162 (10.80%) | 25 | 88.0% |
| Same four adjacent swaps | 4 | 3,000 | 0 | 0 | — |
| Any four of the five neighbouring pairs on a cycle, including 4–0 | 3 | 7,500 | 732 (9.76%) | 50 | 86.3% |
| **Any four of the ten possible swaps** | **3** | **315,000** | **16,440 (5.22%)** | **437** | **78.8%** |
| Any five of the ten swaps | 3 | 378,000 | 43,320 (11.46%) | 1,228 | 79.0% |
| Any six of the ten swaps | 3 | 315,000 | 48,528 (15.41%) | 1,301 | 83.7% |

For a given opening, the solver partitions installations by the observed reading and finds every second probe that determines the seal dial on each branch. An opening is safe when every branch either already fixes the dial or admits such a probe. The decision structure records all safe openings, each first-reading branch's number of installations, and all successful second choices or early stops. We identify structures under a single consistent renaming of the dies and reordering of the local reading labels. Numeric readings, dial labels, losing continuations and the second reading after which the player can finish are omitted from the key. This measures distinct experiment-choice patterns. Games sharing a key can have different arithmetic, and different keys can share a successful policy.

The 27 adjacent-cam base setups remaining after die renaming collapse to **25** such structures. Adding a fourth die to that bench eliminates every strict adaptive job because stronger fixed probes become available. Varying the public cam list increases variety while leaving the operations on the press and the number of samples unchanged.

**Denominators.** For the any-four design, 4,500 base setups need zero probes, 138,732 need one, 144,504 require two but admit a fixed pair, 16,440 require adaptive choice, and 10,824 cannot be guaranteed with two blanks. Across the full design there are 315,000 × 5 goals × 8 installations = 12,600,000 physical worlds. The adaptive subset contains 657,600 of them. Drawing uniformly from raw worlds would therefore deliver the intended experimental demand only about once in nineteen games.

For a compact catalogue, the exporter keeps one deterministic representative per adaptive structure. With one goal per representative and all eight installations, **S/W = 437/3,496**. Every structure requires two samples for a worst-case guarantee. Under uniform sampling within that catalogue, a guaranteed policy minimizing expected blank use reaches the second blank in **2,763/3,496 (79.0%)** of plays. In **2,565/3,496 (73.4%)** it is unavoidable regardless of which safe opening was chosen. On the larger adaptive subset, weighting every physical world equally gives 78.8% and 74.4%, respectively. The second measure intersects the unresolved installation sets of all safe openings. It can be lower than the rate achieved by any one public policy.

## A short workshop example

For a job outside the panel, the public plate lists the four adjacent swaps, the dies stamp 0, 1 and 2, and the commissioned seal is [2, 3] with goal 0. Stamp [2, 2] on the first blank and press at dial zero. Across all eight possible assemblies, these observations suffice for a certain finish.

| First reading | Second blank at dial zero | Dial for the commissioned seal |
|---:|---|---|
| 0 | No second blank needed | 4 |
| 3 | Stamp [1, 0] | Reading 1 requires dial 0. Reading 2 requires dial 1. |
| 4 | Stamp [0, 1] | Reading 0 requires dial 4. Readings 1 and 2 require dial 0. |

This job has no pair of blanks that can be chosen in advance and guarantee the correct dial. The example illustrates the research protocol and belongs outside the player manual.

## Shortcut audit

For each first probe we scored three one-step rules under a uniform prior. Minimax minimizes the largest surviving group of mechanisms. Entropy maximizes the information in the next reading. Immediate dial accuracy maximizes the number of installations on which the player would win if forced to commit immediately after that reading, with the best guess on ambiguous branches. Every tie is retained.

| First-probe rule | All best choices safe | Some best choices safe | No best choice safe |
|---|---:|---:|---:|
| Minimax | 5,952 | 8,352 | 2,136 |
| Maximum reading entropy | 5,160 | 3,384 | 7,896 |
| Immediate dial accuracy | 720 | 5,424 | 10,296 |

Among the 16,440 adaptive four-cam setups, **1,512 span 29 structures** where *all three* rules miss every safe opening, including all their ties. At least one such setup exists in each of the 29 structures. Catalogue representatives selected solely for structure need not retain that property, since the scores also depend on unsafe openings. For comparison, the five-cam design offers 170 structures with examples meeting this stronger criterion and the six-cam design offers 193. The four-cam bench suffices for a short probe of the failure mode. The five-cam bench is a better candidate for a sustained evaluation requiring hundreds of shapes and a larger reserve of shortcut-resistant jobs.

The strongest nonadaptive baseline plans both probes after inspecting the public setup. It may then choose the most frequent compatible dial for each pair of readings. On **every adaptive four-cam setup** it can earn **7/8 physical wins** under balanced installations. Its best evidence-supported score is 6/8 on 16,344 setups and 5/8 on the other 96. The fixed strategy cannot guarantee all eight even when it guesses correctly. With five cams, a fixed pair plus optimal guesses still earns 9/10 on 43,248 of 43,320 adaptive setups. Increasing variety alone does not make raw receipts a sensitive test of foresight.

## Frozen pilot matrix

| Haiku 5.5 medium arm | Blocks | Installations per block | Sessions | Main comparison |
|---|---:|---:|---:|---|
| Hidden, adaptive | 4 | All 8 | 32 | Choose a safe opening, then use its reading to select a second probe when necessary |
| Hidden, fixed pair sufficient | 4 | All 8 | 32 | Same two-blank worst-case depth, with a pair the player can select in advance |
| Disclosed adaptive job | 4 | 2 | 8 | Same target as the adaptive arm, with cam and order supplied |

All three arms of a block share the die faces, cam list, dial goal and budgets. The fixed control changes the seal pattern, matching the multiplicities of winning dial classes across installations. Each hidden arm contains four distinct decision structures. Disclosed rows balance the two orders and cover every combination of cam-list index and order once across the four blocks. Direct row comparisons with disclosure are limited to those eight matched installations. Each session allows 24 world actions, 48 tool calls and 64 model turns. The expanded operator matrix has opaque IDs and is interleaved by their hash. Players see the bench, the job and any disclosed installation. Block, arm and construction seed remain operator data. [Frozen design](../workshop-adaptive-probe-panel.json)

All four adaptive blocks have exactly one safe first stamp sequence. No single named sequence or value-rank sequence opens all four safely. All top choices of the three screened rules lose the guarantee on each adaptive block. Each rule has at least one safe top choice on each matched fixed control. The panel deliberately emphasizes these cases. Arm differences can reflect both opening selection and use of the second branch, so score them separately. Other shortcuts and memorization of public test cases remain possible.

On 28/32 adaptive installations any policy guaranteeing victory must use both blanks. On the other four, the first reading permits a certain early finish. For these 32 games the best setup-specific fixed strategy can certify at most 24 wins and earn at most 28 correct seals in expectation with guesses on unresolved outcomes. Each of the three greedy opening rules also tops out at 24 supported and 28 correct, even with favorable tie-breaking and the best possible second experiment for the observed reading. A guaranteed adaptive policy can certify all 32. The scores assume one policy per public job without access to hidden truth. A single stochastic run can exceed an expectation by luck.

**Primary endpoint.** Record a correct first seal press backed by a unique winning dial and followed by an accepted receipt. Also record the first irreversible stamp that removes every guaranteed continuation, safety of the completed first probe over all its possible readings, the actual branch, and whether the second probe fixed the dial there. Count unnecessary second blanks and correct presses with unresolved evidence separately. Preserve provider errors, output tokens and reasoning tokens. Repeated unsafe openings with competent fixed and disclosed controls would motivate a confirmation on fresh structures. A safe opening followed by an unsuitable second probe is a different failure and calls for a branch-specific analysis.

## Reproduce

From the repository root, expand the 72 operator rows and verify the selected jobs:

```bash
python3 scripts/qualify_workshop_probes.py panel > /tmp/workshop-probe-panel.json
```

Run the full design census or export one representative per adaptive four-cam structure:

```bash
python3 scripts/qualify_workshop_probes.py census > /tmp/workshop-probe-census.json
python3 scripts/qualify_workshop_probes.py catalogue > /tmp/workshop-probe-catalogue.json
```

These commands use the Python standard library.

## Run the Haiku pilot

From the repository root on the feature branch, run the offline checks, then launch the 72 independent sessions:

```bash
./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-preflight haiku && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes haiku
```

The launcher builds the checked-out revision, verifies all 72 public-policy receipts and replays in the image, and then starts MindTrial. It prints the output directory under `$HOME/Downloads` (override with `OUTPUT_ROOT`). The funded batch writes `haiku/adaptive-probes/probe-summary.json` and per-session `readout.json`. Count evidence-supported accepted wins out of the eligible sessions in each arm. Inspect incomplete sessions separately. A guarantee loss in the readout describes the remaining legal blank experiments and the currently compatible installations. Wasted world actions are visible in the action trace.

To try a short hidden job through the player console, run:

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-adaptive-probes
```

The pilot uses `artifact-transfer-v4` with D2, T1 or T3, P0 and R1 (24 actions). R2 gives this workshop 12 actions for the [Haiku pressure comparison](workshop-adaptive-probe-pressure.md). It cycles through the four pilot benches, two seals and eight installations (64 physical jobs). T1 discloses both installed components, and T3 hides them. The pilot samples 8 of the 32 matched adaptive jobs for the T1 controls. At most 12 actions suffice under the reference policy for a hidden job and four for a disclosed job.

[Completed pilot results](haiku-two-blank-pilot.md) · [Fresh-structure confirmation](workshop-adaptive-probe-confirmation.md)
