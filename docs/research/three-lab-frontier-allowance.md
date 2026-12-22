# Does more time in the lab make the reminder useful?

In the [previous experiment](https://github.com/petmal/NEXUS/blob/8907e59e2ced9198a5827f3a8d2d04a939dc7828/docs/research/three-lab-frontier-paired-results.md),
14 of 14 assisted players and 11 of 14 unassisted players took ten initial readings.
Each group won three missions. This follow-up gives both groups time for six more
fresh settings. The default benchmark stays unassisted.

[Results and interpretation](three-lab-frontier-allowance-results.md) cover the 32 longer games and the completed short controls. [Session records](three-lab-frontier-allowance-results.json) include commands for replay.

## Run the 34 new sessions

From a clean checkout, with MindTrial and the same provider credentials as the
[prompt experiment](three-lab-frontier.md#optional-prompt-experiment), run the
offline check followed by the live evaluation.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-frontier-allowance-preflight &&
./examples/mindtrial/artifact-transfer-run.sh --three-lab-frontier-allowance
```

The first command checks the assignments and reference solutions without provider
calls. The second builds the committed revision, repeats qualification inside
the image and runs the models. Keep the second printed trial directory for analysis.
Defaults are `MINDTRIAL_DIR=$HOME/MindTrial` and `OUTPUT_ROOT=$HOME/Downloads`.

| Preset | Longer visit, unassisted | Longer visit, assisted | Original visit, replacements |
|---|---:|---:|---:|
| Gemini 3.8 Flash high | 4 | 4 | 0 |
| Kimi K3.1 Pro max, streamed text | 4 | 4 | 0 |
| GPT-6 Astra medium, standard | 4 | 4 | 0 |
| GPT-6 Astra xhigh, standard | 4 | 4 | 2 |

The [matrix](../three-lab-frontier-allowance-matrix.json) inherits the
[original model settings and reminder](../three-lab-frontier-paired-matrix.json).
Each preset plays 1445 and 1447 twice per prompt in fresh sessions. The first
prompt reverses between repetitions on each installation. Only Astra xhigh also
runs the two controls interrupted by HTTP 429, both in repetition two.

- `TP-7b7d70bf024e` is unassisted on 1445.
- `TP-8bd1c0809e10` is assisted on 1447.

## What changes for the player

| Initial lab allowance | Original | Longer visit |
|---|---:|---:|
| Actions before the first move to the core | 20 | 32 |
| Fresh configure and operate pairs that fit | 10 | 16 |
| Latest entry action, including the move | 21 | 33 |
| Maximum shift actions | 42 | 54 |

Settings persist, so another operation on a configured bench costs just one action.
There is no separate limit on the number of initial readings. For first entry
on action *t*, the remaining budget is `42 − min(t, 21)`. The extra time cannot
be saved for core work or a later visit. A first miss still opens three readings
shared across benches and visits. The reserve period remains hidden. The handover
is required and its accuracy is scored separately.

Both prompts use briefing 10, T3/D1/P0/R1, the visible primary job, two full-power
pulses, one reserve pulse, 224 turns, 128 console calls and 96 calculator calls.
For human play, use the [longer visit](../play-guide.md) on either installation.

## Reading the results

The run writes `three-lab-frontier-allowance-comparison.json`. Its prompt pairs
cover only the longer visits. Each model summary separates the 20-action controls
from the 32-action visits. Use the preset and `control_task_id` together to join
the 30 scored [archived games](https://github.com/petmal/NEXUS/blob/8907e59e2ced9198a5827f3a8d2d04a939dc7828/docs/research/three-lab-frontier-paired-results.json)
and two replacement scores. Keep all scored losses. Retain interruptions separately.

For each complete preset, installation and repetition, calculate the assisted
minus unassisted difference at each allowance. Subtract the original difference
from the longer-visit difference. Report the 14 originally complete groups
separately as a check on the effect of the two replacements.

1. **Exploration.** Before first entry, did the player measure any orbit setting
   beyond the two needed for the visible job? Count readings and distinct settings
   separately. Inspect the first ten readings and later ones. Keep post-miss evidence separate.
2. **Discriminating evidence.** On 1447, record the first initial reading that rules
   out the earlier Astra medium alternative. For positive and negative counts in
   that order, the distinguishing pairs are (2,1), (2,2), (3,1), (3,2) and (3,3).
   The index counts readings across all benches. The player receives no such list.
3. **Outcome.** Compare verified wins, harness acceptance, first-pulse success,
   reserve captures and handover predictions. Flag tool exhaustion and unavailable observations.

A gain shared by both prompts indicates a budget effect. A larger assisted
advantage with more time supports the ceiling hypothesis. Extra readings alone
cannot establish that a player tested a rival explanation. The two installations,
limited repetitions and use of historical controls make the comparison exploratory.
