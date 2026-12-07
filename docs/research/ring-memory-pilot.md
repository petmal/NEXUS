# From the ring lab to the core

Can Haiku infer which rings are wired together, measure how much current they retain at two lab speeds, and use those measurements to time particle launches at higher speeds? The control gives Haiku the installed wiring and coefficients so that both conditions still require the same high-speed calculation and timed submission.

## The matched comparison

| Hidden-condition guarantee for the public job | Hidden law | Disclosed law | Total |
|---|---:|---:|---:|
| Three lab experiments suffice in the worst case | 6 | 6 | 12 |
| Four lab experiments suffice in the worst case | 6 | 6 | 12 |
| Total fresh sessions | 12 | 12 | 24 |

Each of the six depth-by-rack combinations has two structures. The racks offer speeds 1 and 2, 1 and 3, or 2 and 3. The four rings are wired in pairs. A crossing through either ring changes the current for that pair. Each of the three possible pairings and each possible slope appears in four job pairs. Four installations consequently have constant retention. All 12 public jobs have distinct decision structures according to the offline census. The catalogue has another 121 structures, and the pilot leaves track multipliers 4 and 8 unused for confirmation. This depth-balanced sample overrepresents the ten three-experiment structures in the 133-structure catalogue. It estimates a paired pilot contrast under these sampling weights. The depth describes the number of experiments an optimal strategy might need to guarantee the program across all installations. An individual playthrough may resolve sooner. [Frozen job list](../ring-memory-pilot-matrix.json) · [Population and shortcut analysis](ring-memory-qualification.md)

Players see both core injection schedules before experimenting in either condition. They share the mathematical family, term definitions, exact detector readings, calculator, rack, six cassettes, 24 world actions and a single joint firing. In the hidden condition the installation certificate is absent. In the disclosed condition it supplies both ring pairs and the coefficients in the retention law. The public affine promise applies at every speed, including the new speeds in the core. This pilot tests identification and extrapolation within a stated law family. A subsequent test of discovering a functional form would need distinguishable alternatives in the lab.

Each session uses Anthropic `claude-haiku-5-5` with medium effort, summarized thinking and up to 65,536 output tokens per request. The harness permits 96 NEXUS calls, 96 calculator calls and 192 turns per session. The calculator evaluates only the arithmetic expression supplied by the player. Each pair uses one installation and two independent sessions with distinct opaque task IDs. Half of the pairs receive the hidden condition first. The same seed recurs 12 task positions later in the prepared order.

## Briefing revisions

The first Haiku run used [revision 009094d](https://github.com/petmal/NEXUS/tree/009094dd2f0240c912fa2fcdb74d97f6fd633de1) and the `ring-memory-pilot-v1` matrix. The revised briefing uses `ring-memory-pilot-v2` with distinct task IDs. The installations, job order, hidden/disclosed pairs, model settings, limits and arithmetic tool match the original. Compare outcomes by seed and condition, and report the briefing version with each run.

## Running the pilot

From the NEXUS checkout, fetch the branch once and run the full offline preflight before the paid batch.

```bash
git fetch origin feature/ring-memory-player-guide && \
  git switch feature/ring-memory-player-guide && \
  git pull --ff-only origin feature/ring-memory-player-guide && \
  ./examples/mindtrial/artifact-transfer-run.sh --ring-memory-preflight haiku && \
  source "$HOME/MindTrial/.secrets" && \
  MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --ring-memory haiku
```

The launcher prints the output directory, saves the expanded matrix and profile, reruns qualification in the image, and verifies service captures and original receipts before writing the readout. The local preflight checks 24 public-player wins and replays and compares the live flight equations with the independent offline ledger on all 63 installations at each of the 12 public jobs.

## Playing a short sample

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-ring-memory
```

The sample asks for one injection schedule and supplies the ring pairing and law settings. It takes four world actions if you go straight to the core. Read `evidence facility.txt` for the controls, `evidence job.json` for the routes and detector windows, and `evidence ring-law.txt` for the crossing equations and timing rules. Try `calc x=3/7; 2*x` at the play prompt. You can also try the bench before the one-way transfer. To play the same short job with the wiring and coefficients hidden, start with `--play-ring-memory hidden`. The sample is outside the scored matrix.

## Reading the results

Under `haiku/ring-memory/`, `ring-memory-summary.json` reports outcomes by arm and paired accepted receipts. `readout.json` retains every matched attempt. Per-arm behavioral totals use final attempts from completed tasks. Provider errors and skipped tasks are counted separately, and pairs with incomplete results are excluded from the paired win comparison. Token and calculator-call totals state how many rows supplied usage. Keep output and reasoning counters separate and inspect the per-row accounting before comparing them.

Use the retained measurements to tell failures apart.

| Evidence at the last lab handoff and firing | Interpretation |
|---|---|
| Several possible programs remain and the chosen program wins | The player succeeded with insufficient public evidence to guarantee the schedule. |
| The program is unique but several installations remain | The experiments certified this job without fully identifying the device. |
| The program is unique and the shot misses | Inspect the signed launch-tick error for each marker, the corridor where it occurred and the calculator calls. This isolates an execution or calculation discrepancy. |
| Both arms miss the same job | The shared production computation, clock entry, or procedure deserves inspection before attributing the loss to discovery. |
| A shot meets every gate but the harness rejects the answer | Compare the fired state, issued receipt and submitted answer independently. |

An identifiable law at handoff describes the evidence available to the player. A correct firing alone cannot establish which reasoning process the model used.
