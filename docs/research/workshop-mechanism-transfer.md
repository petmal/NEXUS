# Reconstructing a workshop drive and using it on a new seal

The [action-budget experiment](four-die-action-budget.md) found that Haiku chose safer sequences under pressure but still earned 11/16 evidence-supported wins at either budget. This pilot changes what an experiment must reveal. Two ways of assembling a press agree on every ordinary, one-row impression. A player can use two dies on the same calibration blank to test the order of the parts, then use the result on a different commissioned seal. The primary model is Claude Haiku 5.5 at medium effort.

## The two-row job

The player has a press, the ribs, bands and grooves dies, one two-row blank, a pre-stamped seal and 24 actions. Each named die stamps a publicly listed row value from 0 to 4. The blank can take one stamp or two in order, including a repeat. Pressing permanently sets its impression. The seal arrives with its own two row values. The same press and gauge serve both pieces. Set a dial, press the seal, carry it and finish at the requested reading. There is no target preview.

The press loads row 1 into a register that holds one number. A one-row piece goes straight to the gauge. On a two-row piece the cam and feed each act once. The cam reads the current register value. For example, a 2–3 cam changes 2 to 3 and 3 to 2. Every other number passes through as it is. The feed adds row 2 to the register modulo five.

| Installed order | What the cam acts on |
|---|---|
| Cam first | The value from row 1, before the feed adds row 2 |
| Feed first | The sum of rows 1 and 2, already reduced modulo five |

For every piece, the gauge displays `(final register + dial) modulo 5`. The manual gives the effects of both parts. Only their assembly order is hidden in the challenge arm. A player can predict the new seal by reconstructing the drive or by computing an equivalent prediction table. New games use revision 2 of the press manual. Games saved with the original wording retain revision 1 for replay.

## Qualification before model testing

We enumerated two cam mountings, 60 assignments of three distinct die values to the named dies, and 25 ordered seal patterns. Of the **3,000** candidate setups, 1,680 require different winning dials under the two assemblies. The released generator indexes **126** setups directly. Every admitted setup meets all of the following conditions.

- Every one-row impression gives the same reading under both drives, at every dial. At least one two-stamp experiment separates them. Reversing at least one informative sequence makes it uninformative.
- The two drives require different dials for the commissioned seal. No blank sequence produces the seal’s pair of predicted readings, even after adding a common offset modulo five. This includes repeated dies, all nine ordered pairs and, since their readings agree across drives, all one-row blanks.
- For the same public job, both assemblies are possible. The hidden twins share the complete initial player interface. The disclosed control adds the installed order to the manual. It uses the same press, inventory, goal, budget and hidden truth as its matched challenge.
- A public reference player earns and replays a verified receipt in at most eight actions in the hidden arm and four in the disclosed arm. The 24-action allowance leaves room for handling errors. Only the blank and the seal are expended.

**Variety and experimental depth.** The 126 setups, five goals and two assemblies give 630 public jobs and **1,260 hidden worlds**. Grouping worlds by which ordered pairs of *named* dies distinguish the drives gives **54/1,260** distinct experiment-choice patterns. Allowing the dies to be renamed gives **10/1,260**. These counts group different numeric readings and winning dials when the same choices reveal the order. Every hidden world requires one informative blank reading for certainty, and that blank requires two stamps. No hidden world requires two successive readings. The limited variety makes this a focused pilot for composition and transfer.

## Frozen Haiku matrix

| Condition | Distinct public setups before disclosure | Installed orders per setup | Fresh sessions | Purpose |
|---|---:|---:|---:|---|
| Hidden drive | 8 | 2 | 16 | Select a separating experiment and apply its result to a new seal |
| Disclosed drive | 8 | 2 | 16 | Execute the same transfer when the assembly is supplied |

Each setup has a different experiment-choice pattern even after die renaming. Four use each cam mounting. Both conditions are interleaved with opaque task IDs. Each session allows 48 tool calls and 64 model turns. The operator preflight checks every compiled game, including the public surfaces, paired truths, reference receipts and ordered-pair coverage. [Frozen matrix](../workshop-composition-matrix.json)

**Shortcuts and evaluation.** Ordinary readings can support at most 8/16 correct hidden seals across the balanced twins for a deterministic player using only that information. Any single fixed named stamp sequence separates the drives on four or five of the eight setups. Even the best such sequence, with optimal final predictions and a guess on each unresolved pair, can cover at most 13/16 hidden worlds. A player that selects a sequence using the public part rules can determine the dial on all 16. The eight setups were selected for varied experiment choices, so model rates characterize this panel.

The primary outcome is a correct, evidence-supported first seal press followed by an accepted receipt. The readout also records the stamped sequence, whether it distinguished the drives, remaining orders and dials before pressing the seal, a wrong press after decisive evidence, and a correct physical press without a receipt. Provider errors and repeat attempts are counted separately. Per-session output and reasoning tokens retain the accounting label supplied by MindTrial.

Compare the hidden and disclosed results on each seed. If Haiku succeeds with disclosure but loses the guarantee on multiple distinct hidden setups, inspect its sequences before expanding the panel. If it identifies the drive and then presses the wrong dial, the error lies in applying evidence to the new job. Similar losses in the disclosed controls also implicate arithmetic or execution. Near-perfect supported wins in both arms would establish a ceiling for this two-order pilot. Fresh experiment-choice patterns would be needed for a confirmation run.

The follow-up [two-blank qualification and proposed matrix](workshop-adaptive-probe-qualification.md) measures whether the first reading must determine the second experiment.

## Play or run

From the feature branch, start a short hidden sample outside the model matrix:

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-composition
```

From the NEXUS repository root, qualify the matrix locally, then run Haiku:

```bash
./examples/mindtrial/artifact-transfer-run.sh --composition-preflight &&
source "$HOME/MindTrial/.secrets" &&
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --composition haiku
```

The live command prints the output directory. Under `haiku/composition/`, `composition-summary.json` holds the arm totals and `readout.json` retains the individual evidence and outcome records. Keep the full directory for replay.
