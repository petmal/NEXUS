# Artifact transfer facility

## Implementation and trial stages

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

Append `astra` or `flash` to run one model. `OUTPUT_ROOT` selects the parent for a new results directory (default `~/Downloads`). Live mode builds the committed checkout, pins all three harness components to the image ID, and reruns preflight inside the image before any provider call.

For each stage, `readout.json` joins MindTrial outcomes to replay-verified service attempts. Read `first_commit.correct` and `first_commit.evidence.classification` together. A compatible correct press leaves at least one losing explanation alive. A guaranteed correct press works in every law consistent with the supplied information and earlier readings. A null commitment means the player never pressed the seal. The subsequent seal output cannot retroactively justify its setting. Report first-press outcomes, verified physical wins, accepted receipts and provider interruptions separately. Keep the operator-only `private-audits/` local; it contains private worlds and verifier secrets. Share the readouts, matrix and preflight when reporting results.

For an interactive sample-only world:

```bash
uv run nexus generate /tmp/artifact-transfer --axis-version 2 --science-family artifact-transfer-v1 \
  --seed 80 --theory-level 3 --discovery-level 1 --planning-level 0 --resource-pressure 1
uv run nexus play /tmp/artifact-transfer/private.json
```
