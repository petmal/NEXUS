# Haiku two-blank confirmation

The pilot found the safe opening on 2/16 adaptive jobs requiring the same die twice and 10/16 requiring distinct dies. Each estimate came from two public benches. This confirmation tests the pattern on four fresh benches per opening type, using the same press, task prompt, manual, model profile and limits. [Pilot results](haiku-two-blank-pilot.md)

## Frozen matrix

| Adaptive opening on the bench | Benches | Hidden adaptive | Hidden fixed pair | Disclosed adaptive | Total |
|---|---:|---:|---:|---:|---:|
| Same die twice | F, H, J, L | 32 | 32 | 8 | 72 |
| Two distinct dies | E, G, I, K | 32 | 32 | 8 | 72 |
| **Total** | **8** | **64** | **64** | **16** | **144** |

The opening type refers to the **adaptive** job on a bench. Its fixed control changes the seal and may have several safe openers. Each hidden arm runs all eight cam/order installations once per bench. The disclosed arm repeats two of the adaptive installations per bench with the assembly supplied. Within each opening type every cam index and order appears once among the eight disclosed jobs. The independent sessions are interleaved by opaque task ID. [Machine-readable recipe](../workshop-adaptive-probe-confirmation.json)

| Matched benches (distinct / repeated) | Safe opening choices on each fixed control, out of 9 | Adaptive installations requiring both blanks, out of 8 per bench |
|---|---:|---:|
| E / F | 5 | 6 |
| G / H | 3 | 7 |
| I / J | 5 | 7 |
| K / L | 2 | 7 |

All eight adaptive jobs have exactly one safe opening. All three one-step rules screened in the pilot miss it, including ties. Each fixed control admits a preselected probe pair and at least one safe top choice under each rule. The two groups have the same distribution of fixed-control opening counts, the same 27/32 installations requiring both blanks, and the same best fixed-policy bounds on adaptive jobs (6/8 supported, 7/8 correct with optimal guesses). Pairs share the goal and disclosed installation indices. Each bench matches its adaptive and fixed jobs on the multiplicities of the winning dials. Across opening types some other features still vary, including the stamped seal patterns and candidate cam values.

All 16 hidden structures are distinct and absent from both pilot arms after canonicalizing die names and reading labels. The eight cam menus are also distinct and absent from the pilot. Default generation still selects the original pilot benches. Confirmation service tasks opt into the versioned catalogue through the operator’s generation options. Players see the ordinary workshop instructions and their job-specific data.

## Readout fixed before model calls

- Preserve the original performance endpoint, an evidence-supported first seal press followed by an accepted receipt. Report physical wins, ambiguous correct seals, incomplete sessions and token coverage separately.
- For foresight, divide safe first probes by all eligible jobs in each hidden arm, including a direct seal commitment in the denominator. Also report the number that tried a blank. Compare the two adaptive opening types and show all four bench rates in each group.
- For follow-up choice, count first readings that leave multiple dials and admit a guaranteed resolving probe with the remaining blank as actually stamped. Among these opportunities count sessions that actually chose such a probe. An ambiguous second experiment can reveal a decisive reading by luck.
- Compare the arms within matched installations. Interpret variation across eight public benches separately from variation across their installations. The pilot motivated the split and stays separate from the confirmation estimate.

## Run from a NEXUS checkout

The Haiku 5.5 profile uses medium effort, summarized thinking, 24 world actions, 48 NEXUS tool calls and 64 model turns. The offline gate checks all 144 rows against the frozen design, compares the wording with the pilot captures, and verifies public-policy receipts and replay before the live launcher starts MindTrial.

```bash
./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-confirmation-preflight haiku && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-confirmation haiku
```

The launcher prints its output directory. Under `haiku/adaptive-probes-confirmation/`, `probe-summary.json` groups results by arm, opening type and public bench. `readout.json` retains the session evidence and token records. To inspect every scheduled row offline:

```bash
python3 examples/mindtrial/artifact-transfer-runner.py expand docs/workshop-adaptive-probe-confirmation.json > /tmp/haiku-two-blank-confirmation.json
```

## Sonnet 5.5 comparison

The [Sonnet screen](../workshop-adaptive-probe-screen.json) repeats all 144 jobs, including both installations where Haiku returned a provider error. It uses the original task IDs, task order, evaluation seed, wording, action allowance and medium-effort Anthropic settings. Only the model changes. There are 64 hidden adaptive, 64 hidden fixed-pair and 16 disclosed jobs. Each opening type contributes half of every arm.

Compare safe first probes and evidence-supported wins by public bench and on installations completed by both models. Count receipts with unresolved evidence, resolving follow-ups, provider stops and output and reasoning tokens separately. For the disclosed controls, retain the split between the six seals with both rows zero and the ten other seals.

```bash
./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-screen-preflight sonnet && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --adaptive-probes-screen sonnet
```

Under the printed output directory, `sonnet/adaptive-probes-screen/probe-summary.json` contains the arm, opening-type and bench summaries. The Haiku confirmation command above still reproduces the original matrix.

## Interpreting a tighter Haiku budget

Twelve world actions suffice to guarantee an adaptive job on each of benches E through L. Each informative blank costs four actions (take, stamp twice, press). The seal costs three (take, press, finish), plus one dial change when needed. To check the minimum, enumerate the nine ordered two-row probes at each unresolved branch. A one-row probe bypasses the cam and feed. At a resolved branch the remaining cost is three actions plus one if the winning dial differs from the initial zero. Minimize the worst branch cost over the remaining probes. Adding a dial to a blank shifts all its readings equally and cannot improve the partition. All eight benches return 12 with two blanks and have no guaranteed policy at 11.

In the Haiku confirmation, 46 eligible adaptive sessions lost the guarantee while stamping the first blank. Of those, 36 already earned a receipt by action 12, including 30 whose evidence fixed the dial. A smaller allowance can change how carefully Haiku prepares its first blank. A receipt under that allowance can still follow an unsafe opening. A targeted comparison would rerun those 46 installations at both 24 and 12 actions in independent, interleaved sessions, with medium reasoning effort and the same tool and turn limits. The paired difference in safe openings measures how often pressure changes the choice on previously missed jobs. Using the original misses as the only control would count ordinary variation between attempts as improvement. The [Haiku pressure matrix and run guide](workshop-adaptive-probe-pressure.md) implement this comparison.
