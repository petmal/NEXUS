# Mixed-pulse core pilot

Can a player learn local timing from a one-ring bench and use it to program two unseen three-ring tracks? The primary arm gives Haiku medium the public geometry, the requested arrivals, an exact service reading and 15 preparations. Four matched controls supply the complete single-winding calibration. The pilot compares learning and applying measurements with applying a supplied record. The first run produced four completed evaluations.

## What the player sees

> Stabilize the facility core. Two tracks send markers toward the center. Program both sources so the matching markers arrive together at the requested times. You have one production shot.

`facility.txt` introduces the frame, its five numbered slots, the A and B markers, each ring's winding and the mounting key. `job.json` lists both tracks in travel order and labels the service launches separately from the measured arrivals. Both tracks must deliver A at slot 0 in both production frames, and B at slot 1 in the first frame and slot 2 in the second. Each source has four programmable launch times, two per frame. The job card lists the order of all eight settings.

The player starts at the control console carrying a logbook. Each bench operation sends a single preparation through the selected winding at key zero and reports both exact arrival slots. The bench also accepts a single grade. Reconfiguration, rereading a record and inspecting the console consume no preparation. Configuring still costs one game action. Transfer closes the lab. Operating the programmed core fires the only shot and reports both tracks' actual arrivals in each production frame. Finishing with the fired logbook issues the receipt on success. The field names, mechanical controls, measurements, transfer and victory procedure are identical in both arms. The hidden briefing discloses the common clock convention and how the key acts on B. The installation, winding family, conserved quantity and candidate programs are withheld.

## Frozen Haiku medium matrix

| Minimum experiments for a finite-family guarantee on the hidden public job | Hidden jobs | Same jobs with supplied calibration |
|---|---:|---:|
| 3 | 2 | 1 |
| 4 | 4 | 1 |
| 5 | 4 | 1 |
| 6 | 2 | 1 |
| **Total fresh sessions** | **12** | **4** |

The hidden jobs use 12 distinct decision structures. The selection sampled the 101,250-world five-slot population in a fixed pseudorandom order (Python `Random(3940).sample(range(101250), 101250)`) and filled each depth quota with previously unseen structures. Four control seeds reuse exactly one hidden job per stratum. On two matched pairs the hidden task appears first, and on two the supplied task appears first. Each task starts a fresh session. The 48-action, 96-tool-call and 128-turn allowances are the same across conditions. A supplied job still has 15 bench preparations available.

The simulation can generate the full population directly. The depth quotas apply only to this diagnostic panel. For interpretation, the native depth-3/4/5/6 world counts are 325 / 21,791 / 68,683 / 10,451. A raw twelve-job pass rate measures this pilot mixture. The finite-family minimum is an operator diagnostic. A player seeing only the briefing has a constructive guarantee using 15 preparations, because it can compose and invert measured responses. Preflight plays that strategy in all hidden jobs and uses the supplied table directly in controls. It verifies the shot, receipt and replay in 34 or four actions respectively. A win alone leaves open whether the player inferred a formula or used a sufficient lookup table.

## First Haiku run

| Calibration | Scheduled | Passed | Failed | Harness errors |
|---|---:|---:|---:|---:|
| Hidden | 12 | 1 | 1 | 10 |
| Supplied | 4 | 2 | 0 | 2 |

Ten tasks stopped on insufficient credit. Two other tasks returned no actionable content with a provider stop reason of `refusal`. All three physical shots stabilized the core and every installation compatible with the corresponding observations supported the chosen program. The scored hidden failure ended before a shot. Usage was available on four tasks. The two hidden tasks reported 72,719 output tokens, including 65,544 reasoning tokens. The two supplied tasks reported 56,238 output tokens, including 51,898 reasoning tokens. With two completed tasks in each arm, the experiment remains open.

The run used revision `dd70146577b809e293df73d162c725d485cd0e38` on [the original pilot branch](https://github.com/petmal/NEXUS/tree/dd70146577b809e293df73d162c725d485cd0e38). The archive SHA-256 is `c1aed74e1b22aeacf4ef7f8abc9d0cbf274ea63661636ebc72820ab0e763928a`. The consolidated pilot preserves the same 16 jobs, instructions, model settings and action limits.

## Run

From the NEXUS checkout, fetch the pilot branch and play a quick human tutorial. It has one ring per track, five preparations, the same controls and the same two-frame goal. This fixture has a one-experiment finite-family guarantee. Use `--play-mixed-pulse-pilot` instead for the first full hidden job.

```bash
git fetch origin feature/mixed-pulse-haiku-followup && \
git switch feature/mixed-pulse-haiku-followup && \
git pull --ff-only origin feature/mixed-pulse-haiku-followup && \
./examples/mindtrial/artifact-transfer-run.sh --play-mixed-pulse
```

Run the provider-free admission check and the Haiku medium matrix from that checkout. The live command rebuilds from the committed revision and repeats admission inside the image before contacting the provider.

```bash
./examples/mindtrial/artifact-transfer-run.sh --mixed-pulse-preflight haiku && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --mixed-pulse haiku
```

The runner prints a new output directory. Start with `haiku/mixed-pulse/mixed-pulse-summary.json`. It separates scheduled tasks, harness outcomes, final attempts with a service, physical shots, stabilized cores, issued receipts and accepted receipts. Reasoning and output tokens each have their own coverage count. A missing reading is reported as unavailable.

`readout.json` preserves every verified attempt per task. Each bench event records its input, observed slots, compatible installation and program counts before and after, and whether a guaranteed calibration strategy still fits the remaining preparations. This calculation assumes the qualified finite family and measures the bench resource. Wasted ordinary actions can also exhaust the separate game budget. The handoff records whether the program is determined and the firing record scores the actual chosen program against the pre-shot evidence. An unsupported transfer can still yield a lucky win. Compare the four matched controls, service faults and verdicts before interpreting small differences as model behavior.

[Frozen matrix](../mixed-pulse-matrix.json) · [Offline qualification and shortcut checks](mixed-pulse-qualification.md) · [Player-facing instructions](../../src/nexus/ontology/mixed_pulse/guide.py)
