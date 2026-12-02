# Deep calibration blanks at seven, eight and nine passes

The six-pass Luna pilot recorded 9/16 wrong first seal presses on the primary deep-blank arm versus 2/16 on its single-pass blank control. The [fresh confirmation](../artifact-transfer.md#fresh-luna-confirmation) tests that result. Before seeing its model outcomes, we asked whether one more depth increase would preserve the need for adaptive experiments.

## Offline enumeration

The comparison gives both deep blanks and the seal the same depth, from six through nine. It uses the existing six-pass die patterns, mark rotation, cam, four mechanisms and two-blank inventory. The matched control still gives a blank one pass. Depths above six are mathematical counterfactuals. The shipped workshop accepts deep blanks at three or six passes.

The 36 layouts below are the generator's admitted **layout and seal-mark pairs** before choosing the goal or hidden mechanism. For each pair and each law, compute the seal output at dial zero, then the winning dial as (goal − output) modulo five. Calculate the readings of each of the three dies at dial zero. A different blank dial shifts every candidate reading equally. Changing the goal shifts every winning dial equally. Neither shift changes which experiments separate the candidates.

For each possible first die, partition the four laws by its blank reading. A group is resolved if its laws all require the same seal dial. First check whether one die resolves all groups, then all fixed pairs of dies, then each possible second die chosen separately within each first-reading group. The table classifies the shortest guaranteed strategy. Several laws may share the correct dial.

| Blank and seal passes | One blank suffices | Two fixed dies suffice, one does not | Only an adaptive second die guarantees victory | Two blanks cannot guarantee victory | Layouts with four distinct winning dials |
|---|---:|---:|---:|---:|---:|
| 6 | 0 | 12 | 24 | 0 | 36 |
| 7 | 36 | 0 | 0 | 0 | 0 |
| 8 | 30 | 0 | 0 | 6 | 0 |
| 9 | 36 | 0 | 0 | 0 | 12 |

On the eight frozen confirmation fixtures, all eight require an adaptive second blank at six passes. At each of seven, eight and nine, one blank suffices in all eight. At eight passes, each of the eight has just two distinct winning dials. A player may settle the right action even when the hidden mechanism is still ambiguous.

For example, confirmation fixture 6338 has goal 4. At seven passes the bands die alone gives the following map at dial zero. Blank readings 0, 1, 2 and 3 imply seal dials 4, 0, 0 and 1, respectively. The two middle readings come from different mechanisms that need the same action. On this fixture no single die guarantees the right dial at six passes.

As a sensitivity check, we lifted the existing cross-depth layout admission constraint and enumerated all 3,840 combinations of six mark-role assignments, five offsets, two signs and 64 positive seal-mark triples (each count 1–4). Respectively, 372, 612, 852 and 588 layouts have four distinct winning dials at depths six through nine. Among those, requiring a fixed pair to suffice for single-pass blanks and **only an adaptive pair** to suffice for deep blanks admits **72, 0, 0 and 0** layouts. Six of the original 36 layouts become unsolvable with two blanks at depth eight, which would confound model failure with insufficient information. These calculations do not predict empirical failure rates at untested depths.

## Proposed cross-model screen

If the six-pass Luna confirmation meets its paired decision rule, use fixtures **6136, 6250, 6338 and 6418** for the first comparison. Selection used only public layouts, frozen predictions and schedule order. The four distinct physical setups cover both signs twice, each primary reading triple twice, and all five primary winning dials. Four primary pairs ran the one-pass arm first and four ran the six-pass arm first. The two secondary groups have four pairs apiece.

Each model plays four fixtures × four mechanisms × two blank arms, for **32 sessions**, including eight primary pairs. Reuse the corresponding Luna confirmation sessions. The first wave would add GPT-6 Astra, Claude Opus 5.5, Claude Haiku 5.5 and Gemini 3 Flash (the NEXUS preset uses Gemini 3.8 Flash), for 128 new sessions. GPT-6 Sol and Claude Sonnet 5.5 would fill in the middle of the within-provider comparisons. Grok 4.7 and native DeepSeek Flash would broaden provider coverage. Pin or record the served model versions, reasoning settings, tool limits and provider errors for each batch.

Report deep-only and control-only failures, evidence-supported wins, unresolved guesses, and losses after decisive readings. Repeat-press attempts can identify procedural slips even in a model with a different arithmetic error rate. Eight primary pairs per model can screen for large contrasts. Extend informative comparisons to all eight fixtures before attributing a difference to model tier or family. If the Luna result fails to replicate, inspect the paired failures before selecting a baseline. If stronger models saturate the confirmed condition, changing the calibration die patterns or introducing an unknown cam would be a separate experiment requiring a new identifiability check.
