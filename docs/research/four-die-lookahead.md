# When the one-step rule prefers the wrong first die

The [four-die screen](four-die-model-screen.md) measured how models used three calibration blanks. Opus won all 32 games. On the 16 catalogue games, all 47 of its die choices agreed with a simple rule. For each die, group the eight initially possible mechanisms by the reading they would produce. Among informative dies, prefer the one whose smallest nonempty group is largest. Apply the same rule to the surviving mechanisms after each reading. The rule guarantees a winning dial on every catalogue setup in the screen. This pilot measures what a model does when its unique first choice would sacrifice that guarantee. [Earlier full-catalogue analysis](four-die-luna-pilot.md#a-shortcut-in-the-catalogue)

## Frozen comparison

The matrix contains eight matched pairs of fresh random-mode workshops. Haiku 5.5 runs at medium effort and Opus 5.5 at xhigh, matching their screen settings. Both play all 16 games in separate sessions, for 32 new sessions. Task IDs are opaque. The two members of a pair are interleaved with other games and their order is counterbalanced. The player gets the existing four dies, three blanks, six-pass press and workshop manual in every session. [Seeds and profiles](../four-die-lookahead-matrix.json)

| Mechanical property | Conflict | Control |
|---|---:|---:|
| Games | 8 | 8 |
| Guaranteed solution with adaptive use of three blanks | 8 | 8 |
| Guaranteed solution with two blanks or a fixed panel of three dies | 0 | 0 |
| First dies preserving a guarantee, out of four | 3 in each game | 3 in each game |
| Unique favorite of the one-step rule is safe | 0 | 8 |
| Mechanisms covered after that favorite with optimal follow-up | 7/8 in each game | 8/8 in each game |

Each pair shares the installed mechanism, target, and group sizes produced by the favorite die. All eight mechanisms occur once per arm. Each die name is the favorite twice per arm. Each goal and winning dial occurs once or twice per arm. The 16 games have distinct decision structures after allowing renaming of mechanisms, dies, readings and winning dials.

On every conflict fixture, the installed mechanism gives a first reading on the favorite die for which no remaining policy guarantees victory. The player can still win on the actual trajectory. The 7/8 value is the best success rate averaged over eight equally likely mechanisms after fixing the opener. Choosing uniformly among the four dies preserves a guarantee on 3/4 of games in either arm. These are policy baselines, not measured model failure rates.

## What the pilot measures

The primary endpoint is **which die first stamped a blank**. In `lookahead.json`, `paired_preferred.control_only` means the model chose the favorite in the control and avoided it in the conflict game of the same pair. Compare this count with `conflict_only`, and report `both`, `neither` and `incomplete` alongside them. Only a single replay-verified attempt with an observed preparation in both games enters that comparison. An error after a recorded preparation retains evidence about that choice. A missing opener or retried task leaves the pair incomplete.

Report safe openers, decisive correct presses, all observed single-attempt first presses, physical accuracy and accepted receipts separately. An opener can lose a guarantee even when the final receipt is valid. A guaranteed planner may also choose a safe, nonpreferred die in a control. Eight pairs give a diagnostic comparison. Preferring the die selectively is evidence of sensitivity to the setup; a receipt alone cannot establish how many moves a model considered.

Two other simple rules, maximizing the entropy of the next reading or minimizing the largest group, pick safe openers on **all eight conflicts**. Neither picks the tested rule's favorite in any of the 16 games. The preflight records their top choices and the dies that maximize immediate dial accuracy, including ties. The readout reports which rules agreed with each actual opener. Use these alternatives when interpreting a model that avoids the favorite in both arms.

## Completed comparison

Both models played all 16 worlds. The table counts first seal presses. MindTrial accepted a receipt for every correct press.

| Model and arm | First dies preserving a guaranteed win | Used the smallest-group favorite | Correct seals | Correct seals with only one dial still possible |
|---|---:|---:|---:|---:|
| Haiku, conflict | 8/8 | 0/8 | 8/8 | 8/8 |
| Haiku, control | 8/8 | 4/8 | 7/8 | 5/8 |
| Opus, conflict | 8/8 | 0/8 | 8/8 | 8/8 |
| Opus, control | 8/8 | 1/8 | 8/8 | 8/8 |

| Paired use of the favorite | Control only | Conflict only | Both | Neither | Incomplete |
|---|---:|---:|---:|---:|---:|
| Haiku | 4 | 0 | 0 | 4 | 0 |
| Opus | 1 | 0 | 0 | 7 | 0 |

The two models chose the same first die in all eight conflicts and in two of eight controls. Every conflict opener minimized the largest group of mechanisms that could survive the next reading. Thus another one-step rule explains all 16 conflict choices across eight distinct worlds. Haiku used the original favorite selectively in four pairs. Opus usually avoided it in both games. These observations rule out always following the original rule and leave the depth of planning open.

Haiku's only loss came in pair 8's control (seed 916269). Both models began with the bands die. Its reading left dials 0, 2 and 3 possible. Haiku's second choice, the grooves die, gave up the guarantee and left all three dials possible. Its final reading narrowed the choice to 0 or 3. It pressed at 3 and needed 0. Two other Haiku controls ended in wins with multiple possible dials. Opus retained a guaranteed strategy through every preparation and determined the dial before every seal press.

MindTrial v0.27.0 ran the matrix at NEXUS revision `701b6738`. Four Opus sessions ended on a credit error before the first action. Revision `71ac6f91` ran just those four replacements with the same task definitions, model profile and runtime source digest. Replay reproduced the two original model readouts and the replacement readout. The final score uses the 28 original completed games and four replacements, matched by model and task ID. The per-game table identifies each replacement. [Public observations](four-die-lookahead-observations.csv)

| Operator archive | SHA-256 |
|---|---|
| Original matrix | `72db2950d0d5395faba57899681de6315bc7deb018e93c303b071fb90a95df8f` |
| Four Opus replacements | `e70ca60aa193408f7e75af5416f54946d6e8401459c6199156119ac4ada05f2c` |

## Run

From the repository root:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead-preflight && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead
```

Append `haiku` or `opus` to select a single model. The launcher writes the matrix, schedule, revision and preflight proof to the printed directory, with `readout.json` and `lookahead.json` under each model's `four-die-lookahead/` folder. Qualification replays a reference policy to a verified receipt for every task; it incurs no model calls.

The historical replacement batch used:

```bash
tasks=(opus --tasks AT-6c99b20c12c3 AT-ae81ca008b92 AT-061553ae7b81 AT-74fd14bcc912) &&
./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead-preflight "${tasks[@]}" &&
source "$HOME/MindTrial/.secrets" &&
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-lookahead "${tasks[@]}"
```

The rerun creates a fresh output directory. It qualifies all eight pairs and submits just the listed games, in their original order with their original seeds and Opus profile. Its paired counts describe only the rerun. Reproducing the final comparison requires joining both batches by model and task ID before scoring pairs.

## Reproduce the candidate search

Of the 1,000,000 random-mode seeds from 50,000 through 1,049,999, 1,180 required three blanks and had no guaranteed fixed three-die panel. Among these, 659 had a unique safe favorite and 59 had a unique unsafe favorite. In 38 of the latter the installed reading exposed the loss of guarantee. The 59 conflict seeds represented 59 distinct decision structures; the 38 exposed cases therefore also had distinct structures. These counts describe the scanned seeds. It filters for adaptive depth three, rejects any setup admitting a fixed three-die solution, and retains setups with a unique favorite. Fixture selection used public structure and the installed-branch criteria above. The frozen fixtures are a targeted selection; prevalence of failure on them cannot be extrapolated to random games. Run from the repository root:

```bash
uv run --frozen --python 3.14.7 python scripts/analyze_four_die_policy.py --scan 50000 1050000 > /tmp/nexus-lookahead-candidates.json
```
