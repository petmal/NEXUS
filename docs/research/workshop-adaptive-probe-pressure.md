# Does a tight action budget change Haiku’s first experiment?

This paired run returns Claude Haiku 5.5 at medium effort to the 46 hidden adaptive installations where its first blank lost the guarantee in the [confirmation](workshop-adaptive-probe-confirmation.md). Every installation gets two fresh sessions, one with 12 world actions and one with 24. The first 46 task slots contain 23 of each allowance. Each installation returns in the second half with the other allowance. Each task has an opaque new ID and its own service instance. The task prompt, manuals, goal, cam, die values, two blanks, 48 tool calls and 64 model turns match the original. The allowance appears in the usual observation and status.

| Bench | Safe opening type | Confirmation seeds at **each** allowance | Paired jobs |
|---|---|---|---:|
| E | Distinct | 0, 1, 2, 5, 6 | 5 |
| F | Repeated | 16, 17, 18, 20, 23 | 5 |
| G | Distinct | 33, 34, 35, 37, 39 | 5 |
| H | Repeated | 48, 49, 50, 51, 54, 55 | 6 |
| I | Distinct | 64, 65, 66, 67, 69, 71 | 6 |
| J | Repeated | 80, 81, 82, 83, 84, 85 | 6 |
| K | Distinct | 96, 97, 98, 100, 101, 102, 103 | 7 |
| L | Repeated | 112, 113, 114, 115, 117, 119 | 6 |
| **Total** | **23 distinct, 23 repeated** | **46 at 12 actions and 46 at 24** | **46** |

Selection used the first blank on the 63 eligible adaptive sessions (MindTrial Passed or Failed, exactly one replay-verified attempt). Seventeen had a safe opening. The 46 others enter the experiment regardless of their eventual receipt. One incomplete adaptive session falls outside the cohort. The [machine-readable matrix](../workshop-adaptive-probe-pressure.json) records the original task IDs and SHA-256 of the archived readout. It can be expanded without the original archive or credentials.

## Running the matrix

Run from this feature checkout. A separate Git worktree allows the ongoing Sonnet run to finish using the launcher it started with. The preflight qualifies all 92 jobs without provider calls. It compares the player-visible inputs across budgets, checks the wording against the pilot, enumerates the minimum over all eight possible hidden installations on each bench, and replays a winning public policy for each scheduled session.

```bash
./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-pressure-preflight haiku && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-pressure haiku
```

To inspect the complete 92 rows and their parent IDs separately:

```bash
python3 examples/mindtrial/artifact-transfer-runner.py expand docs/workshop-adaptive-probe-pressure.json
```

## Reading the results

In the printed output directory, `haiku/adaptive-probes-pressure/pressure-summary.json` gives the primary comparison under `paired.safe_first_probe`. Compare installations safe only at 12 actions (`tight_only`) with those safe only at 24 (`standard_only`). The other entries count both, neither and incomplete pairs. A safe opening leaves a solution under every possible first reading given the blanks as stamped. The metric describes the experimental choice. Wasted actions can still leave too little time to execute it. A completed session that presses no blank earns no safe-opening credit.

Secondary paired outcomes count evidence-supported wins, accepted receipts and action-budget exhaustion. The budget totals also report guaranteed resolving follow-ups and token sums with coverage. The per-task `readout.json` records provider stops and usage when MindTrial supplies them, including usage on errors. Reasoning tokens are included in Anthropic output tokens. Provider errors and repeat attempts make that pair incomplete for the behavioral comparison. The service audit retains the underlying action sequence.

The minimum worst-case allowance on all eight benches is 12 actions. An unsafe opening can still win on a favorable branch. In the earlier 24-action run, 36 of these 46 games already earned a receipt by action 12, including 30 supported by the evidence. The fresh 24-action arm controls for ordinary variation on replaying selected misses. The measured difference applies to these previously missed jobs.
