# Who else struggles with deep calibration blanks?

The screen tests whether other models share Luna’s difficulty choosing informative experiments before pressing a single-use seal. Four fixtures were selected from the confirmation panel before Luna’s results were known. Each model plays the same 16 hidden worlds twice in independent sessions. Both arms use a six-pass seal. Only the blanks change from one to six passes. The player gets two blanks and one seal in each game. [Fixture selection and information bounds](deep-blank-depth-feasibility.md)

## Models and reasoning settings

The screen adds 224 sessions across seven models. Reusing 32 verified Luna sessions gives 256 observations. The reference column counts passes out of all 98 scheduled tasks, including errors in the denominator. Scores come from MindTrial set 44 (`mindtrial-eval-all-models-03-2026_44.json`) and the Luna and Haiku follow-up (`20-02-24.json`, MindTrial v0.27.0). These are general-benchmark results at the listed effort. They guide sampling across performance bands. Effort labels are provider-specific, and the workshop measures a different skill.

| Runner key | Native model | Workshop effort | MindTrial passes | Pass rate |
|---|---|---|---:|---:|
| `opus` | Claude Opus 5.5 | xhigh | 96/98 | 98.0% |
| `astra` | GPT-6 Astra | medium | 91/98 | 92.9% |
| `flash` | Gemini 3.8 Flash | high | 86/98 | 87.8% |
| `qwen` | Qwen4 Max | xhigh | 85/98 | 86.7% |
| `haiku` | Claude Haiku 5.5 | medium | 81/98 | 82.7% |
| `grok` | Grok 4.7 | xhigh | 71/98 | 72.4% |
| Archived | GPT-6 Luna | medium | 71/98 | 72.4% |
| `mistral` | Mistral Large 4 | high | 62/98 | 63.3% |

Astra and Haiku use medium to compare with the archived Luna configuration. Qwen and Flash give the 80% band two independent provider families. Grok and Mistral cover the 70% and 60% bands at their recorded effort. Qwen uses the native Alibaba provider. The exact model IDs, provider parameters and request rate limits are in the [screen matrix](../artifact-transfer-screen-matrix.json).

In the MindTrial follow-up, each model ran the same 98 tasks once at medium and once at xhigh with the same evaluation seed. Luna passed 71 at both settings and Haiku passed 81 at both. Each model gained eight passes on individual tasks and lost eight elsewhere. Among tasks scored at both settings, Luna passed 71/96 at medium and 70/96 at xhigh, while Haiku passed 80/93 and 81/93. On those paired tasks xhigh used 2.87 times as many reasoning tokens for Luna and 2.54 times as many for Haiku. The equal totals support medium as an economical screening setting. A single run per setting leaves the size of any repeatable effort effect uncertain.

## Matched Luna baseline

MindTrial v0.27.0 ran the Luna confirmation on NEXUS revision `e38a111546f70a2bfdd2ff481903c966e36da98c`. The short screen preserves the original task IDs and relative order for fixtures 6136, 6250, 6338 and 6418. Counts below are wrong first seal presses per eligible session. The last two columns count paired worlds. [Verified Luna observations for these 32 tasks](deep-blank-luna-screen.csv)

| Cam activity | One-pass blanks | Six-pass blanks | Wrong only with six | Wrong only with one |
|---|---:|---:|---:|---:|
| Three consequential exchanges (primary) | 2/8 | 5/8 | 3 | 0 |
| Zero exchanges | 1/4 | 1/4 | 1 | 1 |
| Two exchanges that cancel | 1/4 | 2/4 | 1 | 0 |
| All | 4/16 | 8/16 | 5 | 1 |

All 12 one-pass wins had evidence that uniquely determined the dial. Of eight six-pass wins, three had decisive evidence and five still permitted other dials. The primary gap on the short panel was three games out of eight. On the full confirmation panel it was three out of sixteen. Use the exact matched rows for cross-model comparisons. [Full confirmation](../artifact-transfer.md#fresh-luna-confirmation)

## Run the screen

From the NEXUS feature branch, run offline qualification, load the provider credentials and start the screen. Each model receives 32 fresh sessions with the original prompts, world seeds, evaluation seed, tool and turn limits, and a zero-retry policy. The version, image ID, matrix, qualification and per-model configurations are retained in the printed live output directory.

```bash
./examples/mindtrial/artifact-transfer-run.sh --screen-preflight && source "$HOME/MindTrial/.secrets" && MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --screen
```

To split the run across batches, append distinct model keys to `--screen`, for example `--screen qwen grok mistral`. Each invocation creates a new output directory. Select only outstanding models when resuming between batches. The full screen requires six native provider credentials and a MindTrial build supporting the model parameters in the matrix. The existing three-pass human sample is available with `./examples/mindtrial/artifact-transfer-run.sh --play-blanks`.

## Read the results and consolidate

For each model, `<model>/screen/blank-summary.json` gives group, arm and paired outcomes. Compare the primary eight matched pairs first. Report both directions of discordance and the number eligible. Inspect the paired controls, evidence-supported and ambiguous wins, losses after decisive evidence and the first preparation that removed a guaranteed route. Keep harness errors, skipped sessions, retries and games without a seal press visible. The short screen has enough resolution to identify large differences. A single primary game moves an arm’s rate by 12.5 percentage points.

Retain the output directories for review. The summaries, runtime revision, image ID, and preflight can be shared. Keep private service audits, verifier secrets and raw provider logs out of the public PR. Once all seven model runs are accounted for, consolidate the workshop stack into one self-contained PR against the default branch. Include the screening outcomes, an executive summary from the introductory workshop through deep blanks, the limits of the comparison, and reproducible commands. Review the combined diff, rerun qualification and replay checks against the retained results, and verify CI on the consolidation head before marking it ready to merge.
