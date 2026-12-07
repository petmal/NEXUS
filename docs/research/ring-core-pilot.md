# Ring-core transfer pilot

Can a player learn enough in two independent labs to stabilize a core it can fire only once? We vary when the player sees the job card. Every matched pair has the same grade, geometry, hidden installation, equipment and action allowance. Each run starts a fresh NEXUS session and a fresh MindTrial task.

## What the player gets

> Stabilize the facility core. You have one live shot to land a marker on the last ring and leave it there at speed zero. Start at the lab console with your logbook already in hand.

The briefing defines grade, speed, diameter, tile, tick, ring and job card. It describes motion and the limits on what can influence each instrument. The hidden manual supplies no equations, parameter ranges for private coefficients, candidate theories or suggested calibration sequence. All three grades, both ring diameters and every gap from one to four tiles are available. A launcher experiment reports speed. A one-ring fixture reports outgoing speed. A two-ring fixture reports both outgoing speeds, with a distinct null if the second ring never activated. Every lab run starts fresh. The core combines the launcher with three rings on one track. No lab can reproduce that assembly.

For example, a target-first job card can specify grade 1, ring tiles 6, 8 and 11, and diameters 1, 2 and 1 in travel order. A player who observes an outgoing speed of 2 on tile 6 can predict that the next tick will activate the ring on tile 8. The outgoing speed there is a separate experimental question. A target-later player knows the range of possible jobs and receives the exact card on transfer. Transfer closes the labs in both arms. After the shot the player must finish with the logbook and submit the issued victory code.

## Frozen Haiku medium matrix

| Job card | Installed law | Jobs | Purpose |
|---|---|---:|---|
| Before experiments | Hidden | 8 | Learn for a specific assembly |
| After leaving the labs | Hidden | Same 8 | Prepare for an unknown assembly |
| Before experiments | Supplied | 2 | Check control handling and application |
| After leaving the labs | Supplied | Same 2 | Check the handoff and application |

The two disclosed jobs also appear in both hidden arms. Across the eight installations each pair of short/long spacing coefficients occurs twice. Each of the four gap orders occurs twice. Four hidden pairs encounter target-first earlier in the batch and four encounter target-later earlier. Task IDs are opaque. The action allowance is 64, with 96 tool calls and 128 harness turns. One experiment is one lab operation, irrespective of configuration actions or how many readings the fixture returns.

The matrix covers eight of 18,432 qualified three-ring worlds. The fully stocked design has 31 target-first decision structures and one target-later structure before reveal, under the published equivalence. A player with the finite candidate family can guarantee success in three adaptive experiments target-first or four target-later. The executable preflight uses a simpler seven-experiment calibration witness in the hidden arms. The action allowance also accommodates the independently qualified target-first procedure that uses measured local transitions in up to twelve experiments. Experiment count alone cannot identify which strategy a player used.

## Completed Haiku run

Haiku 5.5 at medium effort earned all 20 receipts. Every shot had a winning setting supported by all installations compatible with the player's evidence. The eight hidden installations each appeared twice in fresh sessions. Delaying the job card increased the number of experiments on all eight, from a median of 9 with the card visible to 23.5 with the card withheld.

| Job disclosure | Accepted / scheduled | Experiments | Output tokens, including reasoning | Reasoning tokens |
|---|---:|---:|---:|---:|
| Target first, hidden law | 8 / 8 | 75 | 75,999 | 54,387 |
| Target later, hidden law | 8 / 8 | 194 | 179,924 | 137,196 |
| Target first, supplied law | 2 / 2 | 8 | 15,852 | 12,361 |
| Target later, supplied law | 2 / 2 | 9 | 17,173 | 13,209 |

Withholding the target increased the cost of preparing for the job while preserving successful transfer on this panel. A human playthrough of the one-ring tutorial illustrated a narrower route to a win. Once the job's grade and ring diameter were known, the lab could search for settings that stopped the marker and copy them to that core. The scored sessions used three rings. Their supported shots show that the experimental evidence sufficed to choose a setting. They do not establish that a player derived a general equation.

The archived MindTrial run used NEXUS revision `7fa881d83295d8a6762c3d6f393abcadc3ec7698`. Its archive SHA-256 is `e34a78213b67e53433379a8103a9b49193418f771d0976cd0bbd6528b62867e6`.

## Run

From a checkout of this feature branch, play the shorter, one-ring human tutorial. Its job card is visible at the start. To play a three-ring job with the same instructions as the hidden target-first arm, use `--play-ring-core-pilot`.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-ring-core
```

Run all 20 fresh sessions from the NEXUS checkout.

```bash
./examples/mindtrial/artifact-transfer-run.sh --ring-core-preflight haiku && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --ring-core haiku
```

The local preflight uses no provider. It checks the paired installations, checks the player surfaces for early disclosure, and runs each scheduled task to a supported shot, a victory receipt and an identical replay. The live runner repeats preflight in the built image.

## How to read the pilot

Start with `haiku/ring-core/ring-core-summary.json`. It separates shots, physically stabilized cores, issued receipts, accepted receipts and harness outcomes. Output and reasoning token totals include the number of rows with reported usage. The per-task `readout.json` preserves every verified attempt, lab setup, reading, before/after installation count and shot. Lab traces distinguish choosing a gap from actually activating its second ring. Compare the two hidden arms by seed and check the disclosed jobs before attributing a failure to discovery.

At transfer, `jobs_supported` counts how many of the 96 possible jobs have at least one setting guaranteed by the observations then available. Each job may use its own setting. `revealed_job_supported` checks that condition on the actual job. At firing, the audit scores the player's **specific** settings before using the result. A player can prepare adequately and still choose a wrong setting. A player can also stabilize the core with settings that fail in another installation consistent with the same observations. These evidence scores are relative to the qualified installation family. A win by itself demonstrates successful application on that job. It cannot distinguish a symbolic theory from a sufficient table of component readings. Eight pairs support a first look at failure modes; repeat on fresh jobs before estimating a model-wide effect.

[Qualification and shortcut checks](ring-core-qualification.md) · [Frozen matrix](../ring-core-matrix.json)
