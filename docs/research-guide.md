# Research with NEXUS

NEXUS makes small interactive experiments reproducible. It checks physical
success exactly, records what the player saw and did, and can compare a decision
with the evidence available at that time. It does not measure intelligence with
one universal number. A useful result identifies a model, its settings, a world
family, the tested condition, and the limits of the evidence.

For a first experiment, start with [the worked comparison](benchmark-guide.md).
For field-level definitions and schema dispatch, use the [metric reference](reference/metrics.md).

The [160-game three-lab study](research/three-lab-benchmark-results.md) compares
19 configurations across installations and repeats. Its [reproduction notes](research/three-lab-benchmark-methods.md)
show how to check the measurements, decisions and scores offline.
A [follow-up on experiment choice](research/three-lab-return-experiments.md)
compares five games with identical capture readings before the first miss.

## From a world to a claim

1. **Specify the family and profile.** The ontology defines legal laws, public observations and the acceptance rule. Generation selects one instance. Keep the compiled world on the operator side; the player receives the manifest and listed evidence.
2. **Check what was proved.** Run `nexus qualify WORLD/private.json`. For an existing file rejected by schema or world checks, the command returns a JSON failure report and exits with status 2. Read the family certificate and its assumptions: a replayed winning procedure proves a solution exists; a shortest-path proof additionally establishes a physical optimum. A worst-case guarantee over publicly indistinguishable worlds answers a different question. The [repair conformance proof](repair-live-conformance.md) shows what is needed to lift an offline bound into an executable strategy.
3. **Measure the attempt.** The engine checks the committed state at `finish`. A receipt certifies success for this episode. It does not certify a belief, inference chain or empirical difficulty level. Use terminal evidence diagnostics where supported and preserve the harness verdict separately.
4. **Check what generalizes.** For training, split by world **before** tuning on traces. Record the generator version, laws/behavior classes, selection procedure and which splits were exposed to the model. A fresh numeric seed can encode the same behavior. For a stronger transfer test, reserve law structures or whole families, and label that as a different evaluation distribution.

For a worked extension, run `uv run --frozen python examples/ontologies/revision_example.py`
as a trusted operator. It generates a revision world, executes a public reference
policy and checks replay. The [author guide](ontology-author-guide.md) describes
schema registration, transition semantics, public evidence, independent checks
and how to earn a family-specific difficulty claim. This is a built-in extension
mechanism, not a runtime loader for arbitrary third-party code.

The [historical experiments](research/historical-experiments.md) compare ring memory, mixed pulses and coupled capture. The [task outcomes](research/historical-experiments.csv) separate physical attempts, harness errors, verified wins and reported usage.

## Define the question before the run

Choose one primary contrast. To study resource pressure, keep laws, target,
layout, information and interface fixed while changing the action allowance.
To study investigation, compare hidden laws with their disclosed-law control.
To study dependencies, compare coupled and independent subgoals with matched
size and resources where possible. Disclose any remaining difference.

Theory (**T**) concerns the supplied theory; discovery (**D**) concerns the
experiments/inferences needed; planning (**P**) concerns action structure and
logistics; resource pressure (**R**) concerns the allowance above a reference
cost. Their numeric settings have family-specific meanings. A minimum number of
observations is an information bound, not a proof of difficult reasoning.

For exact level definitions start with the family and axis version:

| Setting | Where to look before using a numeric level |
|---|---|
| Legacy (v1) | [Legacy difficulty](difficulty.md) gives the D0–D4 probe guarantees, P0–P3 logistics and finite resource rules. For example, the introductory R0 demo starts with 19 actions. |
| Scientific T/D (v2) | [Design and supported semantics](scientific-investigation-design.md#approved-semantic-contract): T0 resolved control, T1 exact laws, T2 a correction of known form, T3 missing structure. D0–D5 describe investigation structure, from supplied evidence to constructed experiments. Not every family implements every level. |
| Planning, breadth and resource contrasts | [Fresh matrix](fresh-world-guide.md) gives exact combinations, options and allowances. P0 can have one room and still require a long plan. Coupling and horizon can be ontology options, not numeric P levels. R0 is uncapped where supported in v2; the tight and relaxed formulas are family-specific. |

Qualification means the declared finite-world checks passed. It is separate
from empirical calibration: a qualified world can still be easy for every model.
Registration in the ontology catalog alone implies neither property.

### What the lab can teach about an unfamiliar core

The [three-lab executive summary](three-lab-core.md) follows the experiments from the first four-model comparison through [briefing 7 and Stages A–D](research/three-lab-briefing-7-results.md) and the [briefing 8 precision and transfer pilot](research/three-lab-precision-results.md). The [single-job session table](research/three-lab-sessions.csv) and [extended trial records](research/three-lab-precision-results.json) use separate denominators. The [briefing 9 design](research/three-lab-recovery.md) varies when the lab can reopen. The [original screen](research/three-lab-recovery-results.md) and [combined results after reruns](research/three-lab-recovery-rerun-results.md) separate recovery after new experiments, recovery with the lab locked and performance on a new track.

The [reserve period experiment](research/three-lab-reserve-period.md) tests whether a single new measurement improves the first capture on that track. The [completed comparison](research/three-lab-reserve-period-rerun-results.md) combines nine original scores with 15 reruns. It also checks the [earlier ring finding](research/three-lab-ring-handover.md) against the new sessions before pooling all 59 scores. The [frontier comparison](research/three-lab-frontier.md) keeps the new briefing unassisted and isolates the optional prompt test. The [frontier results](research/three-lab-frontier-results.md) explain why three reserve schedules fit the players’ measurements yet missed, and give one legal experiment that separates the competing predictions.

The [initial lab allowance experiment](research/three-lab-frontier-allowance.md) tests whether more time to measure before first entry changes the benefit of the optional reminder. The [matched results](research/three-lab-frontier-allowance-results.md) distinguish taking more readings, selecting informative experiments and applying the evidence to a new job.

The [matched installation challenge](research/three-lab-orbit-pair.md) turns two explanations of the 1447 measurements into playable installations. Both accept the same primary schedules. Their reserve cores require different launches. The [strong-model results](research/three-lab-orbit-pair-results.md) show which readings players chose and why every missed reserve schedule fits a competing equation.

| Design | What qualification established | Experiment decision |
|---|---|---|
| Two-beam transport | Two fixed exact readings identify any of the 36 installations. A slow-speed procedure repairs 3,900 of 4,116 faulty worlds on the universally repairable layouts. | Hold the paid trial. [Transport study](research/two-beam-qualification.md) |
| Five-slot mixed pulses | The population has 715 decision structures across 101,250 worlds. A six-preparation adaptive strategy guarantees repair. | Only four tasks were scored before the run ended. All three shots succeeded. [Pilot](research/mixed-pulse-pilot.md) · [Qualification](research/mixed-pulse-qualification.md) |
| Single-ring load and drive | The fully equipped bench gives two decision structures across 2,916 worlds. Three experiments and an optimal guess win 95.06%. | Retain the example as a shortcut control. [Load and drive study](research/ring-load-drive-qualification.md) |
| Speed-dependent storage | The two-speed population yields 133 structures. The lab rack can identify the installed curve and wiring, which determine the clock settings at core speeds 5 and 7. | Haiku won all 12 pairs with the original briefing. [Ring pilot](research/ring-memory-pilot.md) · [Qualification](research/ring-memory-qualification.md) |
| Coupled cassette | Four matched setups require different schedules under the two charge interactions. The first capture shifts the second pickup. | Haiku won all 13 scored jobs with equations and 0/8 without. Opus won 2/3 selected Hard losses. [Cassette pilot](research/coupled-cassette-pilot.md) · [Shortcut check](research/historical-experiments.md#a-shortcut-that-limits-the-claim) |
| Fixed coils and orbital pickup | Allowing the second marker to reach a later passage admits 734 of 1,080 jobs. On 111 jobs the slower marker can physically miss the first pickup even with continuously adjustable clocks. | On the original core all four models won when given the job or equation forms. On three fresh hidden-law cores Astra won 3/3 with the job visible and the same 2/3 at medium and xhigh with it sealed. [Astra replication](research/three-lab-astra-replication-results.md) · [Disclosure follow-up](research/three-lab-screen-followup-results.md) · [Earlier screen](research/three-lab-screen-results.md) · [Five Opus conditions](research/three-lab-opus-smoke-results.md) · [Qualification](research/three-lab-passage-qualification.md) · [Matrix and human play](research/three-lab-passage-pilot.md) |
| Multi-charge core | Withholding the initial period raises the worst case to four readings on each of 16 added layouts. One of the two screened jobs requires extrapolation beyond the orbit bench. | On the same two jobs Haiku and Opus at medium effort won 0/4 with equations and job hidden, 3/4 with equations supplied and 2/4 with the job visible. [Haiku pilot](research/three-lab-multicharge-results.md) · [Effort results](research/three-lab-multicharge-effort-results.md) · [Briefing 6 qualification](research/three-lab-passage-pilot.md#effect-of-the-initial-period) · [Retest and extrapolation](research/three-lab-multicharge-retest-results.md) · [Disclosure results](research/three-lab-multicharge-disclosure-results.md) · [Matrix and command](research/three-lab-passage-pilot.md#briefing-6-disclosure-screen) |
| Three labs with a one-way airlock | A ten-reading empirical controller solved 1,813 of 2,032 equally weighted installations. It predicted the full set of winning schedules on 965. | On 15 matched hidden-law pairs, models took 145 readings and won twice with the job sealed. With it visible they took 146 readings and won ten times. [Stages A–D](research/three-lab-briefing-7-results.md) · [Observations and shots](research/three-lab-briefing-7-results.json) · [Stage A command](research/three-lab-passage-pilot.md#stage-a) |

The studies use different physical jobs and rules for treating two experimental trees as equivalent. Their structure counts describe variety within each design. The reports give each denominator and the results of its shortcut tests.

## Record separate outcomes

| Dimension | Question |
|---|---|
| Harness result | What did the external evaluator return, including its raw error? |
| World result | Did an accepted `finish` produce a valid victory receipt? |
| Physical goal | Was the mission state actually reached, even without a successful finish? |
| Evidence support | Did the available public evidence support the chosen decision, or was it only compatible with it? |
| First eligible submission | Was the first physically eligible attempt supported/correct, before feedback from rejection? Use `first_eligible_submission_*` in mission-performance-v4 where available. Historical `first_submission_*` fields describe the first accepted `finish`, including procedural failures. |
| Resource trajectory | When, if ever, did a valid continuation become impossible within the remaining budget? |
| Availability | Did billing, rate limits, transport, or provider failure interrupt the attempt? |

Do not count an API outage as a reasoning failure. Conversely, an outage does not
erase a demonstrable earlier planning error. Report both facts. An unplayed row
is unassessed. Preserve every attempt; rerun selection must not silently replace
unfavorable outcomes. Show explicit denominators and the rules for exclusions.

Evidence diagnostics are family-specific. Missing support analysis means
unavailable, not unsupported. A physically correct guess can win without being
justified by the observed evidence. That is a different result from a supported
win. Terminal information is unavailable to the player during an active attempt.
Private operator reports can inspect active attempts and must remain private.

Measurement counters describe information gain, not planning efficiency.
`redundant_measurements` counts observations that do not narrow the candidate
worlds; a necessary state-changing operation can contribute to that counter when
the laws are already disclosed. Use exact physical costs and `excess_actions`
where available to assess wasted actions. Read bounds from the family's scoped
certificate: plugin worlds can leave shared legacy generation fields such as
`optimal_action_count` at zero even when their certified plan cost is positive.
That default is not a zero-action optimum. In `nexus solve` output,
`plan_action_count` is the cost of the returned private plan. Only use
`optimal_action_count` as a baseline when it is non-null: a replayed winning
plan proves it is possible to win at that cost, not that every win costs as much.

## Reproducibility record

Save the compiled episode and accepted-action trace. A seed alone is insufficient:
source, dependencies, family options and public presentation also matter, while
fresh identity/verifier secrets may differ. New legacy episode IDs are opaque;
saved historical episodes retain their original IDs. Pin the exact source commit,
locked Python environment, image ID/digest, harness version, model provider/ID,
reasoning setting, temperature, output mode, token/tool/action caps, retries,
timeout, date, and all task/config hashes. Record provider routing if known.

Use [CITATION.cff](../CITATION.cff) when citing the software. Also identify the
exact commit and experiment artifacts in the paper or supplementary material;
a project citation alone does not identify a reproducible experiment. No release
date or DOI is declared in this citation; use the tested revision explicitly.

The optional `--audit-dir` export produces an operator-only directory:

| File | Contents |
|---|---|
| `binding.json` | Runtime source digest, Python and protocol versions, world/evidence identity, generation metadata |
| `private.json` | Compiled world **including the verifier secret** |
| `exchanges.jsonl` | Captured public request/response exchanges, including rejected requests and retries |
| `trace.jsonl` | Accepted actions with before/after hashes, events and receipts |
| `outcome.json` | Actual final state hash, replay state hash, performance, evidence and physical-cost diagnostics |
| `manifest.json` | File hashes, coverage counts, and whether export closed normally |

The directory is created exclusively, with owner-only permissions on POSIX.
For current artifacts, `evidence_binding_version: presented-evidence-v1` identifies
two hashes of the filename-to-text map. `compiled_evidence_sha256` covers the
underlying family records; `public_evidence_sha256` covers the text served to
the player, including presentation wording. Both use NEXUS canonical JSON
(sorted keys, compact separators, UTF-8). The audit and startup log also bind
`player_manifest_sha256`, including mission, goal, controls and episode ID.
Compare evidence hashes across matched worlds; compare full manifest hashes
only for the same instance. Older startup logs and matrix rows used the name
`public_evidence_sha256` for compiled evidence; older private audit bundles
already hashed the presented evidence. Interpret archived hashes with their
generating version.

Public capture is bounded to 10,000 exchanges and 16 MiB retained data; HTTP body
capture is additionally capped at 2 MiB per request/response. Exceeding a limit
marks coverage incomplete. Journals are appended during play. A crash can leave
an open manifest or partial tail; retain it as partial evidence. This is not a
power-loss durability guarantee or a resumable session file.

`nexus verify-audit DIR --json` requires matching runtime source. It checks file
hashes, bound episode ID, protocol/presentation versions, generation metadata,
player manifest, compiled and presented evidence, and initial state against the compiled world. It replays committed
actions with the original verifier secret and checks lifecycle closure, exchange
counts and order. It also recomputes game-derived
performance, evidence witnesses and physical continuation costs from that trace.
`game_metrics_verified` reports this check. Invalid-action, duplicate-request and
protocol-conflict counts need the public transcript, so they are explicitly listed
in `unverified_outcome_fields`, along with assistance and provider/receipt-validation
metadata. Their presence in a bundle does not certify them.
For an offline readout, `nexus.protocol.audit.load_verified_audit(directory)`
returns the verified summary and the exact episode and trace used in replay.
Keep that object private. It contains the verifier secret. Use `verify_bundle`
when you only need the summary. Exchange order and coverage are checked one
JSONL record at a time. The workshop and laboratory readouts select their
analysis by registered family ID and reject unsupported families.

Metric reconstruction uses the recorded compiled world and its declared reference
bounds. It does not rerun the whole world-qualification search:
`world_qualification_rechecked` remains false. Use
`nexus qualify DIR/private.json` to recheck episode admission and the family's
documented proof/preflight command for stronger population-level guarantees.

The command fails or returns a nonzero exit
for incomplete coverage. It does **not** independently reconstruct every public
response, authenticate the external provider, or certify inference settings.
Checksums detect byte changes; they do not make an editable bundle tamper-proof.
Human-play capture records semantic session calls, not terminal keystrokes or
rendered pixels. HTTP capture covers application responses, not network timing.
Provider logs and configuration belong beside, not inside, the game trace.

Audit storage belongs to the calling framework or operator. NEXUS writes portable
files and verifies them without depending on MindTrial or another harness. For a
containerized service, mount a persistent operator-only parent directory and set
`--audit-dir` (or `NEXUS_AUDIT_DIR`) to a new child directory for each attempt;
NEXUS creates that child itself. The harness records which attempt owns the bundle
and its episode ID, allows graceful service shutdown, then collects and verifies
the files. Preserve interrupted exports as partial evidence. Keep this storage
outside the player's filesystem and tool access. Bounded container logs are not
a substitute for an audit bundle.

Do not publish private bundles or secrets for held-out test worlds. If you later
release a world and its solution for replication, retire it from uncontaminated
evaluation. Scrub provider credentials and unrelated data from external logs.

## Exact physical continuation costs

For disclosed `stateful-planning-v1` and `stateful-interference-v1` worlds,
operator reports use an exact search for the cheapest remaining physical plan.
Costs include picking up the seal, travel, operations and `finish`. They account
for dropped objects and irreversible states. They ignore later evaluator closure
and do not estimate cognition or the experiments needed to learn hidden laws.
Other families, and hidden-law conditions, report this diagnostic as unavailable.

If `spent + minimum_remaining > initial_budget`, success is already impossible
under that budget. `first_budget_infeasible_turn` records the first such accepted
action; `first_unreachable_turn` records a state with no physical solution at any
budget. These are private diagnostics, never an active-player hint service.

## Compare models responsibly

Use passing controls to establish basic tool competence. Then run matched
conditions, multiple fresh seeds and repeated attempts per model/settings pair.
Set the sample size and stopping rule before looking at outcomes. Separate
exploratory screens from confirmatory tests. Purpose-selected challenging seeds
are useful diagnostics but do not estimate performance over random worlds.

Report per-family results, support and physical success, costs, failures and
availability. For uncertainty across repeated trials, account for attempts that
share the same world; treating all attempts as independent can overstate
precision. Model rankings from a small, selected panel are provisional and apply
to the tested settings. Do not infer a universal ordering or equate a model's
product tier with its reasoning performance.

Use public families and development seeds for iteration, reserve held-out seeds
and configurations for confirmation, and document seed-selection rules. Public
source allows players to exploit regularities; varying seeds alone does not prove
absence of memorization. The [latest analysis](research/fresh-world-results-2026-11-04.md)
explains what the present sample supports. [Next experiments](future-experiments.md)
prioritize breadth, dependencies, and resource curves while retaining T/D controls.
