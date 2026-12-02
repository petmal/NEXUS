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

## Observed screen results

MindTrial v0.27.0 completed the seven batches on NEXUS revision `cf2ffa2745220bed768be9eb327cf809829e95c5`. All 224 scheduled task IDs, both preflights, the 224 single service attempts and the seven readouts were independently regenerated or replayed. MindTrial recorded 145 passes, six failures and 73 errors. NEXUS verified 188 wins with the original receipt secrets. There were eight wrong first presses and 28 sessions with no seal press. [224 per-game observations](deep-blank-model-screen.csv) · [32 archived Luna observations](deep-blank-luna-screen.csv)

**Prespecified primary endpoint.** A row is eligible if it has one replay-verified first press and a completed MindTrial pass/fail outcome. Each arm scheduled eight high-activity worlds. Wrong/eligible uses the available rows in each arm. Paired differences count only worlds with both arms eligible. A dash marks an arm or comparison with no observation.

| Model | One-pass wrong/eligible | Six-pass wrong/eligible | Complete primary pairs / 8 | Wrong only with six / only with one |
|---|---:|---:|---:|---:|
| Luna (archived) | 2/8 | 5/8 | 8 | 3 / 0 |
| Astra | 0/8 | 1/8 | 8 | 1 / 0 |
| Flash | 0/8 | 0/7 | 7 | 0 / 0 |
| Grok | 0/7 | 0/7 | 6 | 0 / 0 |
| Haiku | 0/8 | 0/8 | 8 | 0 / 0 |
| Qwen | — | — | 0 | — |
| Mistral | 0/4 | 0/1 | 0 | — |
| Opus | 0/6 | — | 0 | — |

**What happened inside the workshop.** The next table includes every verified first press, including one followed by a harness error. Each model had 16 sessions per arm. A supported deep win is a correct press after the accumulated readings uniquely fixed the dial. The last two columns cover all 32 sessions.

| Model | Correct / observed one-pass presses | Correct / observed six-pass presses | Supported / ambiguous deep wins | Verified wins | MindTrial passes |
|---|---:|---:|---:|---:|---:|
| Luna (archived) | 12/16 | 8/16 | 3 / 5 | 20 | 20 |
| Astra | 16/16 | 15/16 | 14 / 1 | 31 | 31 |
| Flash | 16/16 | 15/15 | 15 / 0 | 31 | 31 |
| Grok | 15/15 | 14/14 | 13 / 1 | 29 | 29 |
| Haiku | 16/16 | 13/16 | 12 / 1 | 29 | 29 |
| Qwen | 16/16 | 15/16 | 13 / 2 | 31 | 2 |
| Mistral | 15/15 | 10/13 | 9 / 1 | 25 | 11 |
| Opus | 12/12 | — | — | 12 | 12 |

Across the seven new models, all 106 observed one-pass presses were correct and evidence-supported. All eight wrong six-pass presses used a dial consistent with one of two remaining mechanisms. Haiku solved all eight primary deep worlds with decisive evidence, then missed two zero-exchange controls and one cancellation control. The high-activity seal trajectory that often defeated Luna did not identify Haiku’s losses. Flash earned 31 supported wins and encountered one provider request error before pressing. Grok had two completed failures without a press and one interrupted session. Grok and Luna both scored 71/98 on the general MindTrial benchmark, yet Grok made 29 correct presses in 29 attempts here.

**A shared failure on world 6886.** Astra and Flash measured ribs and then grooves. Their second reading isolated dial 4. Qwen, Mistral and Grok instead measured bands and ribs at dial zero. Both blanks read zero and left dials 3 and 4 possible. Qwen and Mistral chose 3, the printed goal. Grok chose 4 and won with the same ambiguous evidence. Haiku used a ribs blank and pressed at 3 while an unused blank could still have distinguished the two dials. This world shows why receipt counts alone can obscure experimental skill.

**Provider and harness findings.**

- Qwen used native Alibaba `response-format: text`, xhigh effort and preserved thinking on all 32 tasks. The provider returned text, while MindTrial still expected its JSON result object. The task explicitly requested the bare receipt. In 29 parsing errors, the returned text exactly matched that session’s issued receipt. One further parsing error followed a wrong press. Only two wins passed the parser and validator. The optional plain-receipt follow-up below isolates the run-level parser setting. [MindTrial v0.27.0 parsing paths](https://github.com/petmal/MindTrial/blob/v0.27.0/providers/openai_completions_internal.go)
- All 20 Opus errors had provider stop reason `refusal`. Every affected session read the manifest, observation, facility text and press manual, then took zero accepted game actions. This affected all 16 deep sessions and four single-pass controls. The archive identifies the stopping point and leaves its cause open. A small matched run with the same public materials would be appropriate before interpreting Opus on this design.
- Mistral’s 21 errors comprised ten server/transport errors (eight HTTP 520s, one 503 and one 500), five turn-limit errors, five final-output parsing errors and one empty-actionable-response error. Fourteen occurred after verified victories. Three others preserved wrong deep presses and four had no seal press. These trajectories explain why eleven harness passes understate what Mistral accomplished.
- One Flash request failed with a missing-text error. Grok returned an unfinished answer in two worlds and encountered a connection interruption in a third. A missing press supplies no evidence about the dial the model would have selected.

## Run the screen

From a NEXUS checkout, run offline qualification, load the provider credentials and start the screen. Each model receives 32 fresh sessions with the original prompts, world seeds, evaluation seed, tool and turn limits, and a zero-retry policy. The version, image ID, matrix, qualification and per-model configurations are retained in the printed live output directory.

```bash
./examples/mindtrial/artifact-transfer-run.sh --screen-preflight && source "$HOME/MindTrial/.secrets" && MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --screen
```

To split the run across batches, append distinct model keys to `--screen`, for example `--screen qwen grok mistral`. Each invocation creates a new output directory. Select only outstanding models when resuming between batches. The full screen requires six native provider credentials and a MindTrial build supporting the model parameters in the matrix. The existing three-pass human sample is available with `./examples/mindtrial/artifact-transfer-run.sh --play-blanks`.

### Optional Qwen plain-receipt follow-up

The historical `qwen` profile reproduces the original response contract. Select `qwen-plain` explicitly to add MindTrial's run-level `disable-structured-output: true`. It sends the whole text answer to the existing victory validator. The 32 task definitions, model parameters and game limits are identical. The changed response contract can change model behavior, so keep any fresh run separate from the archived screen. The seven-model default excludes this follow-up.

```bash
./examples/mindtrial/artifact-transfer-run.sh --screen-preflight qwen-plain && source "$HOME/MindTrial/.secrets" && MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --screen qwen-plain
```

### Reproduce the public observations

Each model’s `blank-summary.json` gives the frozen paired endpoint. Its `readout.json` also retains replay evidence when the harness reports an error. To regenerate the public CSV from a retained live output directory, replace the path below with that directory. Empty first-press fields indicate an unobserved press or a non-single attempt. Private service files, receipt strings and raw provider responses stay with the operator.

```bash
screen_dir=/path/to/live-output
python3 examples/mindtrial/artifact-transfer-runner.py export-screen "$screen_dir"/*/screen > screen-results.csv
```
