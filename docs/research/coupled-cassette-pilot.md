# Synchronizing a cassette after the first capture

[Historical results and interpretation](historical-experiments.md) · [Task outcomes](historical-experiments.csv)

A cassette sends a positive marker and then a negative marker through the same ring track. Two packets of opposite charge circulate past the core inlet. The player must catch each marker with the packet of its own sign. Catching the first marker changes both the charge and the tangential speed of the orbiting pair. That moves the second pickup time. The player chooses the ring positions, one of three cassette gaps and the starting tick, then fires once.

The **ring lab** measures marker travel time on a track the player builds. The **orbit lab** measures a steady period or the delay to the next negative passage after a controlled positive injection. The player knows the core job from the start. Both labs close at transfer. The core is the only place the two instruments' behaviors act together.

## Pilot matrix

Haiku 5.5 runs at **medium reasoning effort** in every session. Easy, Medium and Hard designate what NEXUS discloses about the world. Every session has 24 world actions, at most eight readings on each instrument, the same exact-fraction calculator and one core firing.

| Operating condition | Public setups | Hidden installations per setup | Easy T1 | Medium T2 | Hard T3 | Sessions |
|---|---:|---:|---:|---:|---:|---:|
| Negative launch speed 3, available in the ring lab | 2 | 2 | 4 | 4 | 4 | 12 |
| Negative launch speed 5, above the ring lab maximum of 3 | 2 | 2 | 4 | 4 | 4 | 12 |
| Total | 4 | | 8 | 8 | 8 | 24 |

| Disclosure | Information in the calibration record |
|---|---|
| Easy T1 | The ring, orbit and capture equations, ring wiring and every installed constant. |
| Medium T2 | The same equations, allowed coefficient values, installed ring wiring and orbital exponent. The starting period is measured. The installed charge interaction and ring retention coefficients must be inferred if they affect the chosen schedule. |
| Hard T3 | The calibration record is empty. The player gets the job, controls, pickup rules, starting period and the guarantee that local behavior carries over from lab to core. |

The supported profile is D2, P0, R1 at each of the three T levels. Each physical world appears once per disclosure in a fresh session. Within a public setup, changing the hidden charge interaction preserves the ring installation and starting period. The two interactions have disjoint sets of winning programs on all four chosen installations. A single fixed answer can therefore win at most one member of each pair. Across speed conditions we matched ring installation and orbit geometry and adjusted the offered cassette gaps. The speed comparison includes that gap change. Core diameters are available in the orbit lab throughout.

The offline search found 12 distinct three-cassette decision structures meeting the selection criteria among 3,520 public setups. Across those twelve, 516 of 756 matched ring installations had disjoint winning schedules for the two forces. The pilot deliberately selects four such pairs and reserves the other eight structures for confirmation. The [frozen matrix](../coupled-cassette-pilot-matrix.json) identifies the selected seeds and records independent checksums of their complete winning sets. The preflight recomputes the decision structure under all 126 possible installations on each selected setup and replays each of the 24 scheduled conditions to a verified receipt. The Hard reference policy knows the finite family used by the generator. Its success establishes feasibility under that assumption.

The primary comparison is disclosure and success under both interaction laws. The speed split has a further limitation. Holding the force fixed and comparing the entered controls (four slots, cassette number and start tick), three of the four speed comparisons have identical winning control sets. In the fourth, all 100 winning settings at speed 5 also work at speed 3, which admits 116. The numbered cassettes represent different physical gaps on the matched jobs. A win at speed 5 alone therefore gives limited evidence of quantitative extrapolation.

## Running the pilot

Run these commands from the repository root.

```bash
./examples/mindtrial/artifact-transfer-run.sh --coupled-cassette-preflight haiku && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --coupled-cassette haiku
```

The first command is local and needs no provider credits. The live command prints its output directory, builds the service from the committed checkout, repeats preflight in the image, and runs the 24 tasks. It uses the installed MindTrial binary and a Docker-compatible container engine.

### Short sample

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-coupled-cassette easy
```

This separate practice job can be completed in four world actions with full disclosure. Start with `evidence facility.txt`, then read `evidence job.json` and `evidence controls.txt`. Use `evidence calibration.json` for the laws and `calc` for exact arithmetic. You can use either lab before transfer. Replace `easy` with `medium` or `hard` to change the disclosure on the same job.

## Interpreting the readout

Under `haiku/coupled-cassette/`, `coupled-cassette-summary.json` reports each disclosure level and `readout.json` retains individual attempts. Check these outcomes in order.

1. Did the first marker reach its packet? The second pickup is evaluated only after a positive capture. A missing second-pickup verdict means its gate never opened.
2. Did both markers reach their packets, did the player call finish and earn a verifiable receipt, and did it submit the receipt that the harness accepted? These are separately recorded outcomes.
3. Did the player win both members of a force pair? Inspect the experiments available at handoff and firing. A shot classified as `guaranteed` works for every generator installation consistent with the disclosed information and those measurements. A `compatible` shot works for only some. The classification is a statement about recorded evidence within this world family.
4. Compare the selected lab experiments, mixed-packet probes, calculator calls, output tokens and reported reasoning tokens across matched jobs. Each usage total carries its count of reporting tasks. A missing provider measurement is retained as missing. Incomplete force pairs are reported separately.

There are four force pairs per disclosure level. A single win can come from a schedule compatible with either the observed evidence or an untested assumption. Both paired wins, the timing of informative measurements and the evidence at firing give more insight into transfer than an aggregate pass rate alone.

## Three Hard jobs on Opus

This screen asks whether Opus 5.5 can overcome three observed Haiku failures. Each selected Haiku session finished with a scored failure. Opus gets one fresh session per job at medium reasoning effort. The original task IDs, player instructions, physical installations, calculator, action budget and harness limits carry over. Only the provider model ID changes.

| Seed | Negative launch speed | Haiku outcome | What to compare on Opus |
|---:|---:|---|---|
| 986 | 3, in range | Finished without firing. The measurements still allowed all 63 ring installations. | Does it design a ring experiment that narrows the installations enough to choose a schedule? |
| 59 | 3, in range | Caught the positive marker. The negative marker arrived 0.095 tick after its window closed. Changing the cassette alone would have won. | Does it measure the positive marker's exit speed or otherwise predict the second pickup accurately? |
| 437 | 5, above the lab range | A four-ring measurement isolated the installation within the generator family. Haiku stopped in the lab with eight actions left. | Can it turn those measurements, or a different set, into a winning core program? |

The [screen matrix](../coupled-cassette-opus-screen.json) fixes the three original task IDs. Run the following from the repository root.

```bash
./examples/mindtrial/artifact-transfer-run.sh --coupled-cassette-preflight opus && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --coupled-cassette opus
```

Preflight still verifies the full parent panel offline. The live model receives only the three selected tasks. Compare the original Haiku and new Opus `readout.json` by task ID. Check the measurements, programs compatible with the evidence, first firing, individual captures and receipt. Record provider errors separately. Similar failures at the same stage would justify a larger matched screen on fresh worlds. These deliberately selected cases give no population failure-rate estimate.
