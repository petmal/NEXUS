# Can frontier models predict a new job without coaching?

[Unassisted matrix](../three-lab-frontier-matrix.json) · [Optional prompt experiment](../three-lab-frontier-paired-matrix.json) · [Previous results](three-lab-reserve-period-rerun-results.md) · [Human play](../play-guide.md#restore-power-to-nexus)

[Results and interpretation](three-lab-frontier-results.md) cover the original run and both Fable retries. The comparison is closed with one unscored assignment.

**Design fixed before live runs, 19 December 2026.** The main comparison has 16 fresh sessions. It asks how often each configuration restores power on both tracks and how well the player predicts three new observations. A working firing schedule earns full credit, even if the player used an approximation. The handover is required. Its accuracy is recorded separately.

## Run the main comparison

Use a committed checkout and the [usual MindTrial setup](../evaluation-guide.md#use-mindtrial). Point `MINDTRIAL_DIR` at the directory containing the `mindtrial` executable if it differs from `$HOME/MindTrial`. Use a build supporting [reasoning mode and thinking summaries](https://github.com/petmal/MindTrial#readme). The full run needs Docker or a compatible CLI and the usual OpenAI, Anthropic and Google credentials.

First check the matrices, player records, budgets and reference solutions offline.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-frontier-preflight
```

To run all 16 unassisted sessions, use this command once. The live launcher repeats qualification inside the image.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-frontier
```

| Preset | Model ID | Setting | Sessions |
|---|---|---|---:|
| `astra` | `gpt-6-astra` | xhigh, standard | 4 |
| `astra-pro` | `gpt-6-astra` | xhigh, Pro | 4 |
| `fable` | `claude-fable-5-2` | max, adaptive thinking | 4 |
| `carbon` | `gemini-4-carbon` | high thinking | 4 |

Append one or more preset names to either command to select a subset. For example, append `astra astra-pro` to run the eight matched Astra sessions together. Run the remaining presets separately if desired. Each invocation writes a new private directory. Keep the entire directory, including failed services, for audit. Summary comparisons cover only the presets in that invocation.

The [Astra execution modes](https://developers.openai.com/api/docs/guides/reasoning#reasoning-mode) use the same model ID, effort, prompt, tools and limits. Only Pro sets `reasoning-mode: pro`. It can consume more time and tokens. Keep the precise IDs when reproducing this study. [Fable](https://platform.claude.com/docs/en/build-with-claude/effort) streams with a 65,536-token output cap. [Carbon](https://aistudio.google.com/docs/models/gemini-4-carbon) uses explicit high thinking. All profiles request provider summaries when available. Account-specific access, latency, price and provider behavior require live verification.

## Common conditions

- Each preset plays installations 1445 and 1447 twice in alternating order. Each task starts a fresh service. Match assignments by installation and repetition within a prompt condition.
- Briefing 10 uses T3/D1/P0/R1. The primary work order is visible. Equations and the reserve starting period remain hidden. The only model tools are the NEXUS console and the exact calculator. All sessions allow 42 actions, 224 turns, 128 console calls and 96 calculator calls.
- Enter the core by action 21 and start directly at full power. Two pulses are available. A miss opens lab access while another pulse remains. The three return readings are shared across visits and benches. Success opens a single reserve pulse with the lab locked. The negative launch grid is 1/8 tick and the opening spans 3/8 of a distance unit.
- Briefing 10 clarifies the return allowance and the remote ring test. The latter specifies both launch speeds, a single retained coil, unit bench spacing and follower-only timing. It appears only at handover, after the lab locks. The player receives no suggested experiment or fitting method. The unassisted task prompt is unchanged from briefing 9. The single-job generator still defaults to briefing 7.

## Read the results

The top-level `three-lab-frontier-comparison.json` lists matched jobs, settings, reported usage and the Astra comparison. Each preset has a `three-lab-frontier/` directory with `readout.json` and `three-lab-frontier-summary.json`. Inspect the following outcomes in order.

1. **Mission.** Count accepted receipts per scored assignment, with assigned, scored and interrupted counts alongside. Separate physical success and receipt verification from harness acceptance. Keep every scored loss. Use the last service of a scored assignment for its evidence and retain earlier attempts as diagnostics.
2. **Where play stopped.** Separate first full-power attempts and recovery, reserve card reads, first captures per reserve pulse, and both captures per pulse. A positive miss leaves the negative capture untested. A player who never fired at reserve contributes no reserve outcome.
3. **Handover.** Count each prediction among submitted handovers, including after mission failure. Recheck the [slow-pair association](three-lab-reserve-period-rerun-results.md#did-the-ring-result-hold-up) using actual completed measurements on any visit. The leader and follower must launch at 1 with opposite signs through a single coil in slot 1, with zero extra distance for the follower. Report both groups, even when empty. Inspect other leader speeds and changes in orbit diameter separately.
4. **Effort.** Report request duration, calls, input and cache tokens, output and reasoning accounting, and provider charges where available. Preserve missing values. Avoid double counting reasoning tokens when output includes them. Model-specific rate limits affect elapsed time.

In each paired comparison, `first_only` and `second_only` follow the names on either side of `_vs_`. Missing observations count as incomplete for that outcome. With four assignments per preset and two installations sharing one ring law, report raw counts and individual differences. The study cannot establish a model ranking or the causal effect of a freely chosen measurement.

## Optional prompt experiment

Run this separately only when testing the value of a hint. It schedules **32 additional sessions**, including its own 16 fresh unassisted controls. It never runs as part of the main command.

```bash
./examples/mindtrial/artifact-transfer-run.sh --three-lab-frontier-paired-preflight
./examples/mindtrial/artifact-transfer-run.sh --three-lab-frontier-paired
```

The assisted prompt adds one paragraph.

> Before committing to a solution, consider whether alternative explanations could reproduce your observations while predicting a different outcome. Where possible, perform experiments that distinguish them.

On 1445 the unassisted condition comes first in repetition one. On 1447 the assisted condition comes first. Repetition two reverses both orders. The game, settings, budgets and tools are identical. The separate `three-lab-frontier-paired-comparison.json` pairs assistance within each preset and compares Astra modes within each condition. Report these results separately from the unassisted benchmark.
