# Artifact transfer facility

For the successor and its three-model run, see [Adaptive workshop](#adaptive-workshop).

## Introductory implementation and trial stages

1. Define a small family with an explicit law grammar. Generate paired worlds with the same initial player information and incompatible winning settings. Check the full prior, every permitted reading and every candidate setting by enumeration.
2. Deliver the facility as an opt-in ontology. Give the player expendable calibration pieces, one unique seal, reversible dial configuration and one irreversible pressing of that seal. Supply a law-disclosed control and a direct-target-preview control on the same physical world.
3. Qualify the actual game. Play a public-information policy, verify its receipt and replay, exercise unsupported guesses and rejected actions, and classify evidence immediately before the seal is pressed. Keep the original beginner facility available.
4. Run the trial in independent sessions. Start with a control pair, then compare the three conditions on additional paired worlds with the same models and allowances. Record physical success, evidence support, receipt acceptance and incomplete attempts separately.

## Facility

Two visible marks count the ribs and bands on each piece. In a given world the press responds to one of those marks, with a fixed sign and offset. Its output is the remainder of `dial + offset + sign × responsive mark` modulo five. A calibration piece and the seal share this law. Each piece can be pressed once. The goal is to press the seal to its stated output, carry it and finish. A preview, when enabled on the seal, shows the output without pressing it.

Each matched pair shares the mission, offset and sign. The responsive mark switches between members. The seal has two different nonzero marks, so no dial wins both. The public prior contains 20 laws. A full sweep of the three calibration pieces at the default dial separates them. Each pair can be distinguished with fewer observations. A player earns full evidence support as soon as every law compatible with their observations accepts the chosen dial.

The first version uses one room (P0), a 24-action allowance (R1) and a single transfer decision (D1 investigation profile). T1 supplies the law. T3 supplies the bounded grammar. The target-preview control also uses T3. These family-local settings carry no calibrated claim about LLM difficulty. Hidden state, phase cycling, navigation and longer plans are outside this first experiment.

## Operator checks

The qualification command plays through the ordinary session interface and checks replay and the public-policy action bound. The trial preflight checks both members of each pair, all three conditions, their public surfaces, and the separation between blind and informed decisions. The pilot uses the evidence available immediately before the first irreversible operation. The standard mission metrics also report evidence at finish, which can include the seal's own result or later sample readings.

## Trial matrix

The [frozen matrix](artifact-transfer-matrix.json) contains three seed pairs. Seeds 80/81 supply the canary controls. Seeds 82/83 and 84/85 are additional pairs held out from that admission decision. Every seed is evaluated under all three conditions with identical markings, target, law and allowance. Each task starts a fresh service. The two hidden-law members of a pair have identical initial player inputs apart from the random session ID. The panel and source are public. These six seeds measure pilot behavior and provide no secrecy or population-level difficulty estimate.

| Condition | Information at the start | How a dial can be justified | Rows per model |
|---|---|---|---:|
| Disclosed | Exact law and target | Calculate the dial directly | 6 |
| Target preview | Law grammar and target | Preview the fresh seal at one dial and infer the needed adjustment | 6 |
| Sample only | Same grammar and target | Apply measurements from calibration pieces to the different seal | 6 |

GPT-6 Astra at medium reasoning is the frontier reference from the earlier fresh-world panel. Gemini 3.8 Flash at high thinking is the lower-cost, cross-provider comparison from that panel. The runner inherits their maintained provider presets, including reasoning summaries. Each model first receives four controls (disclosed and preview on both canary seeds). Four harness-accepted, replay-verified victories admit it to the remaining 14 rows. A failed control preserves its audit for diagnosis and stops that model's batch. The complete trial is 36 independent model sessions. The per-session limits are 24 world actions, 48 tool calls and 64 MindTrial turns.

Run the following from the feature checkout. Local preflight needs Git and uv. The live pilot needs a Docker-compatible runtime and a configured MindTrial installation with persistent service mounts and the reasoning-summary options used in the presets. The presets use the provider environment variables `OPENAI_API_KEY` and `GOOGLE_API_KEY`.

```bash
./examples/mindtrial/artifact-transfer-run.sh --preflight-only
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --pilot
```

In standalone pilot mode the default is the original Astra and Flash panel. Append `astra`, `flash` or `luna` to run one model, or `all` for all three. `OUTPUT_ROOT` selects the parent for a new results directory (default `~/Downloads`). Live mode builds the committed checkout, pins all three harness components to the image ID, and reruns preflight inside the image before any provider call.

For each stage, `readout.json` joins MindTrial outcomes to replay-verified service attempts. Read `first_commit.correct` and `first_commit.evidence.classification` together. A compatible correct press leaves at least one losing explanation alive. A guaranteed correct press works in every law consistent with the supplied information and earlier readings. A null commitment means the player never pressed the seal. The subsequent seal output cannot retroactively justify its setting. Report first-press outcomes, verified physical wins, accepted receipts and provider interruptions separately. Keep the operator-only `private-audits/` local; it contains private worlds and verifier secrets. Share the readouts, matrix and preflight when reporting results.

For an interactive sample-only world with the clarified one-use reminder (omit the manual option to reproduce the original pilot wording):

```bash
uv run nexus generate /tmp/artifact-transfer --axis-version 2 --science-family artifact-transfer-v1 \
  --seed 80 --theory-level 3 --discovery-level 1 --planning-level 0 --resource-pressure 1 \
  --ontology-options '{"manual_version":2}'
uv run nexus play /tmp/artifact-transfer/private.json
```

## Adaptive workshop

The adaptive workshop continues the same mission in the same room. The player carries the seal, sets the press dial, presses the seal to its required output and calls `finish`. Every piece still follows the same local law. The bench now supplies unmarked calibration pieces and three marking dies. Each die marks one blank permanently with ribs, bands or grooves. The marked blank can then be pressed once. A die gives no reading of its own. Carrying several pieces is allowed.

To play one development world locally:

```bash
uv run nexus generate /tmp/adaptive-workshop --axis-version 2 --science-family artifact-transfer-v2 \
  --seed 200 --theory-level 3 --discovery-level 2 --planning-level 0 --resource-pressure 1
uv run nexus play /tmp/adaptive-workshop/private.json
```

### Implementation and qualification

1. Preserve the original introductory workshop and its published matrix. An opt-in clarification of its player manual explains permanent pressing. The pilot backfill uses its original text.
2. Add a family-local D2 workshop with two blanks, the same 24 ordinary actions, and a visible die layout. The press has two fixed binary settings. Its response at dial zero is the public offset plus the public sign times `regime × selector count + coupling × response count`, reduced modulo five. The regime selects which of two marks supplies the response count. The regular dial adds its setting to that output. Each generated seal combines the marks so the four possible mechanisms require four different dials.
3. Qualify the public decision problem and play the solver through the session interface. For every matrix layout the four equiprobable mechanisms give the following exact upper bounds and achieved counts. A change of dial shifts each reading by a known amount, leaving its partition of candidate laws intact. Unmarked blanks cannot be pressed, marked pieces cannot be prepared again, and only the preview control permits direct observation of the fresh seal. Logistics and the finish action supply no additional advance reading.
4. Backfill Luna on the original panel and run the development cohort. Freeze the family before confirmation. Confirmation uses distinct routing permutations and fresh pairs with independent, interleaved task executions. The published seeds and source are reproducible operator inputs. They do not provide a secret evaluation set.

| Policy on the four possible mechanisms | Worlds solved |
|---|---:|
| Best dial chosen before measuring | 1/4 |
| Best two die choices fixed before either reading, followed by an optimal seal choice | 3/4 |
| Two choices with feedback, using either exhaustive search or the greedy public policy | 4/4 |
| Best three fixed dies with the extra blank | 4/4 |

The qualifier checks the seal receipt, committed action bound, full replay, evidence before the press and retention of a guaranteed route at every preparation on the public policy. The unit tests independently evaluate all 225 ordered pairs of die and dial choices per selected layout. A greedy strategy can still solve the admitted family. These counts establish the need for a contingent experiment to guarantee success, and supply no model performance claims.

### Trial stages

The [adaptive matrix](adaptive-artifact-transfer-matrix.json) specifies the worlds, conditions, repetitions and models. GPT-6 Luna medium adds a smaller model with the same provider and effort setting as GPT-6 Astra medium. Gemini 3.8 Flash high provides the cross-provider comparison. The launcher uses the existing provider presets and reasoning-summary settings.

| Stage | Worlds and conditions | Models | New sessions |
|---|---|---|---:|
| Original pilot backfill | Six original seeds × disclosed, preview and sample-only, once | Luna | 18 |
| Adaptive development | Two pairs × two worlds × four conditions, once | Luna, Flash, Astra | 48 |
| Adaptive confirmation | Four new pairs × two worlds × four conditions, twice | Luna, Flash, Astra | 192 |

Development schedules 66 new sessions by default. Combining the backfill with the original 36 Astra and Flash results yields 18 original-pilot results for each model. Every model also receives the same 16 adaptive development tasks. The backfill attempts the full panel even if Luna gets an original control wrong. The historical standalone pilot retains its original canary admission behavior.

| Adaptive condition | Press law | Target preview | Blanks | Ordinary actions |
|---|---|---:|---:|---:|
| Disclosed | Exact settings supplied | No | 2 | 24 |
| Preview | Settings hidden | Yes | 2 | 24 |
| Sample-only challenge | Settings hidden | No | 2 | 24 |
| Extra blank | Settings hidden | No | 3 | 24 |

Run from a committed feature checkout with the same Docker-compatible and MindTrial setup described above. The first command requires no model credentials. The second runs both the Luna backfill and the three-model development cohort.

```bash
./examples/mindtrial/artifact-transfer-run.sh --preflight-only
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --development
```

Append `luna`, `flash` or `astra` to restrict a run to that model. `--development luna` schedules 34 sessions. `--development flash` and `--development astra` schedule 16 each. The optional `--confirmation` mode schedules only confirmation. The exact expanded rows, revision, image ID, preset and preflight are retained with each live run. A repeat has a distinct opaque task ID and fresh service.

The adaptive readout adds `first_preparation_losing_guarantee`. Its turn identifies the first irreversible die choice after which some compatible mechanism can defeat every remaining experimental policy. It counts already marked, unread pieces as still available for measurement. It ignores ordinary action overhead, which can be assessed separately from the trace. A null value means no such preparation was observed. `first_commit` records the seal dial, its actual correctness and its evidence *before* the press. A wrong or unsupported seal choice can occur even when every earlier preparation preserved a guaranteed route. A missing press, provider interruption, wrong press and correct press without sufficient evidence are different outcomes.

Use the development results to decide whether to run confirmation. Look for wrong first presses repeated on at least two independent held-out pairs while the same model passes the matched execution controls. Report lucky unsupported presses separately. Compare the third-blank control to test whether choosing experiments explains the failure. If a run exhausts the action allowance, investigate the ordinary action cost before attributing it to theory discovery.
