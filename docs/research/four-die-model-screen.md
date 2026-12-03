# Four-die workshop confirmation and cross-model screen

GPT-6 Luna at medium effort missed 8 of 16 catalogue seals and 4 of 16 depth-two random controls. All 32 games had one replay-verified first press. All 20 victories returned an accepted receipt. There were no retries or harness errors. The pilot had recorded 4/8 and 1/8 misses respectively. [Pilot results](four-die-luna-pilot.md) · [Confirmation observations by game](four-die-luna-confirmation.csv)

## What the confirmation established

| At the first seal press | Catalogue | Depth-two control |
|---|---:|---:|
| Correct, readings determined the dial | 6 | 9 |
| Correct, several dials still possible | 2 | 3 |
| Wrong, readings determined the dial | 5 | 4 |
| Wrong, several dials still possible | 3 | 0 |

Six pairs had a miss only in the catalogue, two only in the control, two in both, and six in neither. This meets the rule fixed before the run. All 16 pairs were eligible, catalogue misses reached eight, and catalogue-only misses outnumbered control-only misses. A 16-pair panel leaves considerable uncertainty about the size of the gap on fresh worlds. [Qualification and decision rule](../artifact-transfer.md#four-die-luna-confirmation)

Luna made a blank preparation that gave up a guaranteed solution on 15/16 catalogue games and 0/16 controls. A guarantee covers *every* possible subsequent reading. An actual reading can still settle the dial after the player has lost that guarantee. In fact, nine of the twelve missed seals followed readings that already determined a single winning dial. Report both the quality of the experiment choice and whether the model acted on the evidence it obtained. In the five catalogue games still ambiguous at commitment, the remaining blanks could no longer guarantee a unique dial. In all three ambiguous controls, one further blank could have settled it.

## Matched screening matrix

Luna played the 16 pairs on NEXUS revision `8821f7b6` with MindTrial v0.27.0. Each new model plays those same pairs. Each pair contains one catalogue setup with worst-case depth three and one random-mode setup qualified at depth two. Both offer four dies and three blanks, and both press blanks and seals for six internal passes. For the installed mechanisms, every guaranteed strategy must use three blanks in 12 of the 16 catalogue games. The pilot’s one-step die-selection rule still guarantees victory on all 16 catalogue setups, so success alone cannot establish that a model searched several moves ahead. The task IDs, order, prompts, evaluation seed and limits (48 tool calls, 64 turns) match Luna. One independent session per task gives 224 new sessions and 32 archived Luna sessions. [Screen recipe](../four-die-screen-matrix.json) · [Frozen worlds](../luna-four-die-confirmation-matrix.json)

| Runner key | Model | Reasoning effort | Historical MindTrial passes / 98 |
|---|---|---|---:|
| Archived | GPT-6 Luna | medium | 71 |
| `haiku` | Claude Haiku 5.5 | medium | 81 |
| `astra` | GPT-6 Astra | medium | 91 |
| `flash` | Gemini 3.8 Flash | high | 86 |
| `qwen` | Qwen4 Max | xhigh | 85 |
| `grok` | Grok 4.7 | xhigh | 71 |
| `mistral` | Mistral Large 4 | high | 62 |
| `opus` | Claude Opus 5.5 | xhigh | 96 |

Haiku is the small-model comparison. Grok matched Luna’s general MindTrial score, which makes its workshop performance informative. The panel spans all four requested performance bands at the listed settings. Qwen uses native Alibaba text response mode and MindTrial’s plain-receipt parser. Mistral also uses plain receipts. On the earlier deep-blank screen, Opus returned a provider refusal on every six-pass-blank task. Count any recurrence separately from a wrong dial. [Earlier model profiles, scores and provider outcomes](deep-blank-model-screen.md)

## Screen observations

The [per-game screen data](four-die-screen-observations.csv) contains one row per scheduled task and model in the initial run on revision `a1e3c5e9` with MindTrial v0.27.0. The six non-Gemini profiles contribute 192 primary rows. Join the [32 archived Luna rows](four-die-luna-confirmation.csv) on `task_id` for matched comparisons. The first Gemini batch contributed three presses across three different seeds and 29 depleted-credit errors. Its 32 rows carry `analysis_set=interrupted`. The fresh Gemini batch is pending.

For the main comparison, select `analysis_set=primary`. A within-model pair is complete when both rows for its seed have `eligible_first_press=1`. A blank `correct_first_press` means no seal press was observed. A verified press can survive a later harness error. For example, Qwen's length stop followed a wrong catalogue press. The file records that physical result alongside its ineligibility for paired scoring. The `possible_dials` column lists the winning dials consistent with the observations before the press. The first run archive has SHA-256 `5a7efe951449f02ee9a0b89404a9f125c67c08dc72432580645c26affaf8c663`.

## Run and score

From the feature-branch checkout, run:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-screen-preflight && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-screen
```

Append model keys to either command to run a subset. Optional profiles are `sol` (GPT-6.1 Sol, medium), `sonnet` (Claude Sonnet 5.5, medium) and `deepseek` (native DeepSeek Flash, max). Each adds 32 sessions. Each invocation writes a fresh output directory.

Under `<model>/four-die-screen/`, `screen.json` records within-model paired outcomes and whether remaining blanks could settle the dial. `four-die-summary.json` records the evidence at commitment, the same-task comparison with Luna, final-attempt physical presses, wins and accepted receipts. Compare wrong first presses within complete catalogue/control pairs and report how many pairs qualified. Errors, retries and missing presses are ineligible for that comparison. A verified press can still be counted in the physical totals when a later provider or parsing error occurs. Use `readout.json` and the retained log to investigate those cases.
