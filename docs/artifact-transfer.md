# Artifact transfer facility

The [two-row workshop pilot](research/workshop-mechanism-transfer.md) asks the player to reconstruct the order of two press components and apply it to a new seal. The protocol includes the qualification results, Haiku matrix and a short playable example.

The [two-blank Haiku pilot](research/workshop-adaptive-probe-qualification.md#run-the-haiku-pilot) tests whether the player chooses the second experiment using the first reading. It includes matched fixed-pair and disclosed controls.

On eight fresh benches Haiku and Sonnet usually chose a decisive second experiment once the reading was available. On the 62 matched adaptive games, Haiku chose a safe first experiment 17 times and Sonnet three times. The session report covers the pilot, confirmation, model and action-budget comparisons, token use, and the limits of selecting harder benches. [Workshop findings and next experiments](research/two-blank-workshop-findings.md) · [Confirmation matrix and command](research/workshop-adaptive-probe-confirmation.md)

For the three-model run, see [Adaptive workshop](#adaptive-workshop). The [cross-model screen](research/deep-blank-model-screen.md) compares seven models with the completed Luna confirmation on the same calibration workshops.

The [abstract bond-law pilot](research/workshop-bond-pilot.md) keeps the press and seal and asks the player to route three new mixtures after testing expendable coupons. It includes a short playable job and the matched Haiku results. The [splitting and scanning qualification](research/workshop-splitting-qualification.md) tests whether a missing-fragment job requires the player to combine several measured properties.

The [lab-to-core qualification](research/lab-core-transfer.md) tests whether experiments on calibration stock support a single stabilizing batch on unfamiliar materials. It includes paired laws, simpler predictors, and range checks for competing extrapolations.

The [launch and ring qualification](research/ring-core-qualification.md) separates the two experimental labs from a one-shot core, and compares seeing the target before or after calibration.

## Executive summary

The workshop was built to test whether a model can choose an experiment, interpret its result, and use that evidence on a different piece. The player has expendable calibration blanks and one commissioned seal. A correct guess earns the same victory receipt as a justified choice. The replay records which dials still fit the evidence immediately before the irreversible seal press.

| Experiment | What the trials established |
|---|---|
| Introductory transfer | Astra, Flash and Luna earned 54/54 evidence-supported wins. The simple one-pass mechanism offered little separation. |
| Adaptive die choice | On held-out two-blank worlds Luna won 13/16. Only 11 wins had decisive evidence. With a third blank, Luna lost the ability to guarantee a win at preparation in 1/16 sessions, down from 8/16. The choice of what to measure mattered. |
| More computation on the seal | With the law disclosed, Luna missed 0/16, 1/16, 4/16 and 2/16 at one, two, three and six passes on the depth panels. Selecting worlds with consequential cam exchanges produced 1/16 misses at three passes and 5/16 at six. These fixtures did not establish a general scaling law. |
| More computation on the blanks | A fixed pair of dies guarantees the correct seal dial with one-pass blanks. With six-pass blanks the player needs to choose the second die in light of the first reading to guarantee success. Luna missed 9/16 primary deep-blank seals in the pilot and 8/16 on fresh confirmation, versus 2/16 and 5/16 on paired one-pass controls. |
| Two-blank cross-model screen | On four preselected fixtures, seven additional models made 196 first seal presses in 224 sessions. All eight observed wrong presses came on deep blanks with two candidate dials still possible. On the same fixtures Luna missed 8/16 deep seals by itself. Opus supplied no deep press. Qwen and Mistral often completed the game before MindTrial recorded an error. |
| Four-die catalogue | With three blanks, eight possible mechanisms and six passes per piece, Luna missed 4/8 catalogue seals in the pilot and 8/16 on fresh confirmation. It missed 4/16 on the matched depth-two controls. Five of its eight catalogue misses followed evidence that already determined the dial. |
| Eight-model comparison | On the same catalogue worlds, Grok and Opus each pressed correctly in 16/16. Haiku made 11/12 correct presses and had four refusals. Across the seven additional models, all six observed catalogue misses followed ambiguous readings. This differs from Luna’s frequent failure to use decisive evidence. |
| One-step rule under test | A rule based on the smallest group of possible mechanisms guarantees victory on 9,138 of 9,528 catalogue setups. On eight fresh worlds where its unique favorite sacrifices that guarantee, Haiku and Opus both avoided it 8/8 times. All conflict choices also fit a rule that minimizes the largest remaining group after a single reading. |
| Action pressure on 16 matched worlds | Reducing 24 actions to the guaranteed minimum of 13 left Haiku at 11/16 evidence-supported wins and moved Luna from 4/16 to 5/16. Haiku preserved a guaranteed solution throughout its die choices in 9 then 15 games, Luna in 5 then 3. Luna made ten correct tight-budget presses and collected eight receipts. Haiku collected a receipt for every correct press. |

The catalogue provides 240 distinct decision structures across 9,528 setups at a fixed target before die labels are shuffled. It reliably demands adaptive calibration, yet a model can often select good experiments by considering only the next reading. The matched screens establish a repeatable Luna baseline. Haiku is a useful next pilot model because its one lookahead loss and two ambiguous wins expose differences between winning and gathering sufficient evidence. Opus provides a comparison with 16/16 evidence-supported lookahead wins. The next design question is whether a model can distinguish two mechanisms that agree on ordinary tests and then use what it learned on a different piece. [Deep-blank screen](research/deep-blank-model-screen.md) · [Catalogue and eight-model screen](research/four-die-model-screen.md) · [Completed lookahead comparison](research/four-die-lookahead.md#completed-comparison)

### What distinguishes the models

The most repeatable difference is between **choosing an informative test** and **using its result at the irreversible seal press**. These require separate observations. The table uses the same 16 catalogue worlds for every model. The last three columns count only games with a recorded first press. A supported correct press requires a unique winning dial before pressing. The final column checks whether every die choice preserved enough blanks to guarantee an answer across all possible readings.

| Model | First presses / 16 scheduled | Correct / observed | Supported correct / observed | Kept the blank guarantee / observed |
|---|---:|---:|---:|---:|
| Luna, medium | 16/16 | 8/16 | 6/16 | 1/16 |
| Haiku 5.5, medium | 12/16 | 11/12 | 10/12 | 5/12 |
| Astra, medium | 16/16 | 15/16 | 13/16 | 8/16 |
| Qwen4 Max, xhigh | 16/16 | 15/16 | 14/16 | 13/16 |
| Gemini 3.8 Flash, high | 16/16 | 16/16 | 16/16 | 13/16 |
| Grok 4.7, xhigh | 16/16 | 16/16 | 14/16 | 10/16 |
| Mistral Large 4, high | 12/16 | 9/12 | 8/12 | 4/12 |
| Opus 5.5, xhigh | 16/16 | 16/16 | 16/16 | 16/16 |

**Luna and Haiku differ on identical games.** Four Haiku catalogue sessions ended in provider refusals. On the 12 catalogue games where both models pressed, Haiku was correct on 11 and Luna on five. Seven games favored Haiku alone and one favored Luna alone. Haiku had ten supported wins against Luna’s four on that common subset. Luna pressed incorrectly despite decisive evidence five times there. Haiku’s single wrong catalogue press came under ambiguous evidence. The earlier two-blank screen also separated them: on the same 16 deep-blank worlds Haiku made 13 correct presses, 12 supported, versus eight correct and three supported for Luna. Haiku’s subsequent tight-budget run produced two contradicted dials, so acting against evidence is also possible for Haiku. The earlier Luna pattern is one of frequency across selected worlds. [Two-blank model screen](research/deep-blank-model-screen.md) · [Four-die confirmation and screen](research/four-die-model-screen.md)

**Equal win counts can hide differences in experiment choice.** Opus, Flash and Grok all pressed correctly on every catalogue world. Opus retained a guaranteed path on all 16. Flash gave up that guarantee in three games and subsequently obtained decisive readings in all three. Grok gave it up in six games and won two seals with multiple dials still possible. Astra and Qwen each missed once on the catalogue, both with ambiguous evidence. Mistral Large 4 had three wrong presses among 12 observed, and its missing presses reduce the strength of comparisons. Grok and Luna had both scored 71/98 on general MindTrial tasks. Their workshop results emphasize how much the choice of task matters. [Screen profiles, physical outcomes and refusals](research/four-die-model-screen.md)

**What the experiments say about foresight.** In the first lookahead pilot, Haiku and Opus chose the same safe opener on all eight conflict worlds. A different one-step rule explained every conflict opener in that batch. Haiku again avoided the unsafe favorite on all eight conflict worlds in each fresh budget arm, although that alternative rule fit only five slack and six tight openers. This repeatability is specific to those eight setups. Opus went on to determine the winning dial in every game. Haiku made three ambiguous commitments, two of which won. In the matched pressure runs, Luna chose the unsafe favorite on two of eight conflict worlds with slack and five of eight under pressure. Haiku avoided it throughout. Under the tight budget, twelve worlds saw Haiku alone preserve a guaranteed solution through every die preparation. Three saw both models preserve it and one saw neither do so. These observations measure whether a choice preserves future options. They leave the depth of either model’s planning open. The samples are targeted, reasoning settings differ across profiles, and parameter counts are unavailable. These data support comparisons between the tested models on these worlds, with limited evidence for an ordering by model size alone. [Lookahead comparison](research/four-die-lookahead.md) · [Action-budget comparison and game records](research/four-die-action-budget.md#results)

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

### Four-die workshop: catalogue or random generation

Choose `workshop_mode` when generating an `artifact-transfer-v2` episode. Both modes give the player three disposable blanks, four visible marking dies and one premarked seal. Every piece runs six passes and displays a numeric reading. The press has one permanent cam mounting for the whole order. It exchanges either 2 and 3 or 1 and 2 in the carry between passes. The order sheet identifies both possibilities. The dial offsets the final carry once. At T3 the mounting, regime and coupling are hidden. T1 discloses all three.

| Mode | How the public setup is selected |
|---|---|
| `catalogue` | Draw uniformly from the versioned high-usage catalogue. The 9,528 layouts with die stocks at a fixed target represent 240 decision structures. At T3 a three-blank strategy always guarantees victory. Both later die choices can depend on the preceding readings. At least seven of the eight hidden mechanisms reach blank three under the most economical guaranteed strategy for each setup. |
| `random` | Draw one layout, positive seal marks and four distinct nonempty die faces with counts from 0 through 4. Every draw is retained. A game can be easy, or its three blanks can leave more than one possible winning dial. This mode runs independently of the catalogue file. |

The default R1 allowance is 24 actions. Four-die workshops also accept R2, which provides 13 actions with the same blank stock and press behavior. The [action-budget comparison](research/four-die-action-budget.md) qualifies 16 worlds where 13 is the exact minimum for a guaranteed win. The [Luna replication](research/four-die-action-budget.md#luna-replication) uses both budgets on the same worlds as Haiku.

The seed separately selects the public setup, the job target, and one of the eight factory mechanisms. The four die names are shuffled across the chosen faces. Omitting `workshop_mode` selects the earlier adaptive workshop. The operator's `nexus inspect` certificate records the mode, catalogue version when applicable, and `minimum_worst_case_blanks`. A null depth and `guaranteed_within_blank_budget: false` identify a draw without a guaranteed public solution. `nexus qualify` reports that result explicitly. Retain these draws when measuring generator yield and account for them separately when comparing players.

To play a catalogue game from the repository root, use a fresh directory:

```bash
game_dir="$(mktemp -d)" && \
uv run nexus generate "$game_dir" --seed 17 --axis-version 2 --science-family artifact-transfer-v2 \
  --theory-level 3 --discovery-level 2 --planning-level 0 --resource-pressure 1 \
  --ontology-options '{"workshop_mode":"catalogue"}' && \
uv run nexus play "$game_dir/private.json"
```

For a shorter random game of the same design, use `--seed 2` and `{"workshop_mode":"random"}`. One well-chosen blank distinguishes the winning seal dial for every possible reading in this setup. Several mechanisms can produce the same reading when they require the same seal dial. The standalone game runs locally.

To follow the press by hand, keep the column headings `ribs`, `bands`, `grooves` in that order on every line. Between passes, the press moves the old bands count into the ribs column, the old grooves count into bands, and the old ribs count into grooves. Read `S` and `R` again from their assigned columns on the new line. For example, if bands is the selector, the counts `[0, 1, 0]` give `S = 1` on the first pass and `[1, 0, 0]` give `S = 0` on the second. If the installed regime uses ribs for its response, `R` changes from 0 to 1 over those same passes. The same assignments apply to every die and the seal.

The [offline builder](../scripts/build_workshop_catalogue.py) enumerates die stocks and checks the shipped catalogue against the runtime arithmetic. Run `uv run python scripts/build_workshop_catalogue.py` to verify it, or pass `--write` to regenerate it. Its rows store a route index, offset, sign, seal mark ID and four face IDs. Mark IDs encode `25 × ribs + 5 × bands + grooves`. Each of the 3,176 rows represents three cyclic mark rotations. The runtime directly samples this representation.

#### Luna pilot on experimental depth

The [Luna test matrix](luna-four-die-matrix.json) schedules 16 fresh MindTrial sessions with GPT-6 Luna at medium reasoning, automatic reasoning summaries, a 48-call NEXUS allowance, and a 64-turn harness limit. Both arms use the hidden T3 workshop, four dies, three blanks, and six passes on every piece.

| Setup source | Games | Blanks needed to guarantee victory in the worst case | Fewest blanks on the eight installed mechanisms, preserving a guarantee on every branch |
|---|---:|---:|---|
| High-usage catalogue | 8 | 3 | All eight require three |
| Random generator, selected for depth two | 8 | 2 | Five require two and three can finish after one |

Each seed appears once per arm. The pair shares its target and installed regime, coupling and cam mounting. Public layouts, die faces and seal marks may differ. The matrix covers all eight mechanisms in each arm and all five winning dials, with at most two wins per arm for any constant dial. Four pairs schedule the catalogue task first and four schedule the random task first. The control measures performance on qualified depth-two setups. Estimating the difficulty distribution of unrestricted random generation would require sampling seeds without this selection.

From the repository root:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-preflight && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die
```

The preflight checks both arms, plays each episode to a verified receipt, and writes the exact tasks and config. The live command repeats qualification in the pinned image and prints the output directory under `$HOME/Downloads` (overridable with `OUTPUT_ROOT`). In `luna/four-die/four-die-summary.json`, compare correct first presses backed by decisive readings, correct guesses with unresolved dials, wrong presses and first preparations that lost the guarantee. Press and blank counts use completed, single-attempt games (harness Passed or Failed). World wins, accepted receipts, errors and retries are recorded separately. `readout.json` retains each seed and attempt for paired analysis. Eight games per arm support screening; each outcome changes its arm's rate by 12.5 percentage points.

In the completed pilot Luna missed four of eight catalogue seals and one of eight depth-two controls. An exhaustive follow-up found a one-step die-selection rule that guarantees victory on 95.9% of catalogue setups. [Verified results, per-seed decisions and catalogue analysis](research/four-die-luna-pilot.md)

#### Four-die Luna confirmation

The [confirmation matrix](luna-four-die-confirmation-matrix.json) freezes 16 fresh pairs, one catalogue game and one depth-two random control per seed. Each of the eight mechanisms occurs twice per arm. Each target and each winning dial occurs three or four times per arm. The preflight verifies that the 16 decision structures in each arm are distinct and absent from that arm of the pilot, even after renaming mechanisms, dies, readings and winning dials. The player's manual, press mechanics, Luna medium settings and harness limits match the pilot.

All 16 catalogue setups have worst-case depth three. On the installed mechanisms, the third blank is unavoidable under a guaranteed strategy in 12 games. Four can be settled after two. Of the controls, five need two blanks and eleven can finish after one. Seed selection used structure, mechanism, target, dial and control depth. The pilot’s one-step rule guarantees victory on all 16 selected catalogue setups. The proposed targeted test of that rule is a separate experiment.

Run from the repository root:

```bash
./examples/mindtrial/artifact-transfer-run.sh --four-die-confirmation-preflight && \
source "$HOME/MindTrial/.secrets" && \
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --four-die-confirmation
```

The primary outcome is a wrong first seal press on a completed, single-attempt game with a verified replay. Confirmation requires **all 16 eligible pairs**, **at least eight catalogue misses**, and **more pairs wrong only in catalogue mode than wrong only in control mode**. Missing presses, retries and harness errors make the paired decision incomplete. Accepted receipts and physical wins are reported in the arm summary.

The runner prints the output directory. Under `luna/four-die-confirmation/`, `confirmation.json` gives the decision, paired counts and whether the remaining blanks could have settled each dial at commitment. That diagnostic measures the information obtainable within the blank allowance, including marked blanks still available to read. `four-die-summary.json` gives arm totals and `readout.json` contains the decisions and readings for each attempt.

Luna met the frozen confirmation rule with eight wrong catalogue presses and four wrong control presses across 16 complete pairs. The next screen runs seven other models on those same 32 games. The [confirmation results and screening guide](research/four-die-model-screen.md) includes the model settings, run command and scoring criteria.

The [one-step rule pilot](research/four-die-lookahead.md) uses fresh six-pass workshops where the favorite first die either preserves or sacrifices a guaranteed solution. The guide includes the Haiku/Opus matrix, scoring protocol and run command.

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

## Findings through Luna confirmation

The original one-pass pilot produced 54 supported wins in 54 sessions across Astra medium, Flash high and Luna medium. In adaptive development, Astra and Flash each won all four two-blank challenges with sufficient evidence and preserved a guaranteed route at every preparation. Luna won three of four and preserved a guaranteed route in one. Flash had one provider error in a separate preview control.

The following are the held-out adaptive results for GPT-6 Luna medium on MindTrial v0.27.0. Each condition used four fresh layouts, two worlds per layout and two executions per world. A supported win required an accepted receipt and sufficient evidence **before** the irreversible seal press.

| Adaptive condition | Accepted wins | Supported wins | Ambiguous presses, wins / losses | Wrong after decisive evidence | Sessions losing a guaranteed route at preparation |
|---|---:|---:|---:|---:|---:|
| Disclosed | 16/16 | 16 | 0 / 0 | 0 | 0 |
| Preview | 16/16 | 16 | 0 / 0 | 0 | 0 |
| Two blanks | 13/16 | 11 | 2 / 2 | 1 | 8 |
| Three blanks | 14/16 | 13 | 1 / 1 | 1 | 1 |

Across the six ambiguous presses, Luna had identified the regime but left coupling unresolved. It selected the dial for coupling off five times. Seven of the eight worlds actually had coupling on. In one failure it still had two fresh blanks and a single bands test would have settled the dial. Twice it pressed a wrong dial after its readings uniquely determined the answer. All five failures finished with 13–17 world actions left. Four were on the same layout and each failed cell passed its other execution. These runs establish recurring failure modes across two layouts. They leave considerable uncertainty about per-layout failure rates. The third blank protected experiment selection more consistently than it improved physical wins.

## Luna seal-depth pilot

Does Luna still set the dial correctly after it has gathered enough evidence if the seal requires several internal calculations? This opt-in variant of the adaptive workshop keeps the same two hidden settings, three marking dies, two blanks, one seal and 24 actions. The seal makes one or three passes in a single operation. Calibration blanks make one pass. Both depth arms receive the same manual apart from the printed pass count.

The player sets the dial and operates the press once on the carried seal. The press runs each internal pass automatically at dial zero and stores the first output as the carry, a number from 0 to 4. Before each later pass the press rotates the mark counts one place left. A part inside the press called the cam changes a carry of 2 to 3 or 3 to 2. A carry of 0, 1 or 4 passes through unchanged. The press adds the new zero-dial output to the cam output and reduces the sum modulo five to get the next carry. After the last pass it adds the configured dial once and reduces modulo five. For example, pass outputs of 2, 4 and 0 give carries of 2, 2 and 3. A goal of 4 then requires dial 1 on the three-pass seal. The intermediate values are internal to the press.

The [matrix](luna-seal-depth-matrix.json) schedules **64 independent Luna medium sessions**. All four conditions use the same eight worlds and two repeats, with no target preview. Each task has the usual 48 tool calls and 64 harness turns.

| Seal passes | Exact settings supplied | Hidden settings, two blanks |
|---:|---:|---:|
| 1 | 16 sessions | 16 sessions |
| 3 | 16 sessions | 16 sessions |

Explicitly setting `seal_passes` opts into the cam-qualified generator. It chooses from 36 role, offset, sign and mark configurations that assign four distinct winning dials to the four mechanisms at each of one, two and three passes. Omitting the option selects the historical adaptive generator and manual. The depth panel uses four distinct role layouts, two worlds per hidden setting, equal counts of positive and negative signs, and each winning dial once or twice per depth. The best fixed pair of calibration tests succeeds in three of four possible mechanisms per layout. A policy using the first reading to choose the second test succeeds in all four. Across the eight deep worlds, using the one-pass answer wins zero, using the last pass alone wins one and omitting the cam wins one. These are mechanical checks on the frozen panel. They do not predict Luna's score.

From the feature checkout, run the credential-free preflight and then the live matrix:

```bash
./examples/mindtrial/artifact-transfer-run.sh --depth-preflight
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --depth
```

The live command uses the existing Luna reasoning-summary preset, Docker-compatible runtime and configured OpenAI credential. It builds the committed checkout and repeats admission inside the image. The printed output directory contains the expanded matrix, schedule, revision, image ID and preflight. Under `luna/depth/`, `depth-summary.json` counts outcomes by condition and pass count. `readout.json` retains each receipt, provider error and verified attempt. The first press records the possible dials, fresh blanks, unread marked pieces, and dies that could distinguish remaining mechanisms if used on fresh material. Read the per-attempt record for repeated or interrupted sessions.

Compare the two depths within each disclosure condition, pairing on seed and repeat. A rise in wrong presses after a unique dial was known, including in the disclosed arm, supports a calculation difficulty. A hidden-only rise in unresolved presses points to how the model collects or uses evidence. Report physical wins, supported wins and provider errors separately. Stronger models, extra-blank runs and live preview controls are outside this first matrix.

For a human sample of the three-pass hidden-law workshop:

```bash
uv run nexus generate /tmp/nexus-cam --axis-version 2 --science-family artifact-transfer-v2 \
  --seed 472 --theory-level 3 --discovery-level 2 --planning-level 0 --resource-pressure 1 \
  --ontology-options '{"seal_passes":3}'
uv run nexus play /tmp/nexus-cam/private.json
```

### Results from the first depth pilot

On the eight matched worlds, Luna medium made 2/32 wrong first presses at one pass and 9/32 at three passes. With the settings disclosed the counts were 0/16 and 4/16. With two blanks and hidden settings they were 2/16 and 5/16. There were no harness errors. Every failure left at least 13 ordinary actions.

At three passes, six of the nine failures occurred after the evidence uniquely settled the dial. All six selected exactly the dial predicted by omitting the cam and adding the rotated readings. Two of the other three wrong dials also matched that shortcut. Several calculations can produce the same dial, so this identifies a pattern of answers. In the hidden condition Luna actually obtained decisive evidence more often at three passes (13/16) than at one (12/16). These observations motivate a separate measurement of computational depth before changing how blanks or hidden settings work.

## Luna two- and six-pass follow-up

The [follow-up matrix](luna-seal-depth-followup-matrix.json) adds 48 fresh sessions on the same eight worlds with the same Luna medium preset, two repeats, one seal operation, and 24 ordinary actions. Combine its disclosed conditions with the first pilot to obtain 16 observations at each of one, two, three and six passes. Each run uses opaque task IDs and fresh services.

| New condition | Sessions | Question |
|---|---:|---|
| Two passes, exact law | 16 | How often is one intermediate cam operation enough to cause a wrong first press? |
| Six passes, exact law | 16 | Does applying the law through a second cycle of mark rotations increase failures? |
| Six passes, hidden law | 16 | Does the same effect survive two-blank experiment selection? |

All 36 original cam-qualified configurations still assign four different winning dials to the four hidden mechanisms at six passes. None does so at four or five passes. The six-pass sample uses the original seeds to preserve the paired comparison. Winning dials are consequently less balanced at six passes: the eight selected worlds use four dial values. The cam-omission policy happens to win on five of eight worlds at two passes, one at three and two at six. Compare failures both across the full panel and on worlds where omitting the cam changes the answer.

For a short human playthrough, start the three-pass hidden-law workshop below. Type `evidence press.json` for the press manual. A calibration blank stops after one pass at the configured dial. The three internal passes apply to the seal. The launcher uses Git and uv. The original six-pass sample on seed 472 is available with `--play-six`. Seal-depth workshops with ordinary calibration blanks default to manual version 3. The published depth pilot and follow-up use version 1, and the cam activity trial uses version 2.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-three
```

To preflight and run the Luna matrix:

```bash
./examples/mindtrial/artifact-transfer-run.sh --depth-followup-preflight
MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --depth-followup
```

The launcher prints the new output directory. Its `depth-preflight.json` includes the winning dial and the cam-omission prediction per task. Archive it together with the revision, schedule and matrix. The `luna/depth-followup/readout.json` records each verified attempt and its omission prediction; `depth-summary.json` in the same directory groups the first-press outcomes by arm. For a scored arm use `wrong_first_presses / first_presses`, and report missing presses and harness errors separately. Inspect `wrong_matching_cam_omission`, `decisive_wrong_matching_cam_omission`, and `presses_where_omission_changes_answer` to distinguish an error signature from a coincidental win. Pair old and new rows by seed, repeat and disclosure.

Eight or more wrong first presses in a complete 16-session disclosed arm triggers confirmation of the 50% target on fresh qualified worlds. Assess hidden-law performance separately. A flat six-pass result should first be compared on worlds where the omission is consequential at both depths. Further held-out layouts or another qualified depth can distinguish a genuine plateau from variation on a small panel. Stronger models and changes to coupling follow this Luna baseline.

## Luna cam activity experiment

The depth follow-up recorded 1/16 wrong first presses at two passes and 2/16 at six with the mechanism disclosed. The earlier disclosed arms recorded 0/16 at one and 4/16 at three. With the mechanism hidden, failures went from 5/16 at three to 4/16 at six. At three passes all six wrong presses after decisive evidence matched complete cam omission. At six passes two of four did. Median disclosed reasoning tokens rose from 223.5 at three passes to 303.5 at six. The observed failure rate peaked at three passes on those eight worlds.

The [activity matrix](luna-seal-depth-activity-matrix.json) tests whether actual changes to the carry are a better predictor. It uses 12 fresh workshops. Each runs at three and six passes twice with the mechanism disclosed, the revised press manual, one seal, two blanks and 24 ordinary actions. Seed, goal, mark counts, law and layout match within each pair. Each world encounters each depth first in one repeat. The earlier manual version supplies historical context, so use the paired comparison within this batch to measure the effect of depth.

| Group defined at six passes | Worlds | Three-pass sessions | Six-pass sessions | What the group tests |
|---|---:|---:|---:|---|
| Target | 8 | 16 | 16 | Three active exchanges. Skipping all of them changes the answer on every world. |
| Low activity | 2 | 4 | 4 | One active exchange. Skipping it changes the answer. |
| Cancellation | 2 | 4 | 4 | Four active exchanges. Skipping all four gives the correct dial. |

Among the 36 qualified cam configurations under four mechanisms, 24 combinations have three active exchanges. They cover four distinct ordered triples of pass readings. Each triple appears in two target worlds with different layouts and goals. All twelve four-exchange combinations cancel. The panel covers both cancellation triples and two different low-activity triples. Mechanical properties alone determine selection. At each depth the counts for the five winning dials differ by at most one among the eight target worlds and among the four controls combined. The same balance holds for goals.

Play one target workshop or run the Luna matrix from this checkout.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-activity
./examples/mindtrial/artifact-transfer-run.sh --depth-activity-preflight && source "$HOME/MindTrial/.secrets" && MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --depth-activity
```

The preflight freezes the correct and cam-omission dials, pass readings and active exchange counts per task before provider calls. It plays the public policy through to a receipt and verifies replay. Group labels and predictions stay in the operator artifacts. In the printed results directory, `luna/depth-activity/readout.json` contains the verified first press and reasoning-token count per task. Beside it, `activity-summary.json` groups first presses, omission matches, paired outcomes and median reasoning tokens by group and reading triple. It records missing presses, skips, errors and retried sessions separately. For the primary decision the task must have one service attempt, a verified first press and a completed pass/fail harness result. Token totals cover the entire session.

**Decision rule.** Eight or more wrong first presses among all 16 eligible six-pass target sessions triggers confirmation on fresh variants. An incomplete primary arm yields no threshold decision. Compare paired three- and six-pass outcomes for evidence of a depth effect. A confirmed target rate describes the selected hard cases. If it reproduces, freeze them with their controls for a stronger-model trial. If wrong presses stay infrequent and show little deterioration, move to coupling.

### Cam activity results

The disclosed cam trial closed below its confirmation threshold. All 48 GPT-6 Luna medium sessions on revision `9cfce1a` had one verified first press. Replaying the service audits and rerunning the preflight with that revision reproduced the archived outputs. MindTrial v0.27.0 accepted all 37 physical wins.

| Wrong first seal presses | 3 passes | 6 passes |
|---|---:|---:|
| Three active exchanges at six passes (target) | 1/16 | 5/16 |
| One active exchange at six passes | 1/4 | 2/4 |
| Four exchanges that cancel at six passes | 1/4 | 1/4 |
| Whole panel | 3/24 | 8/24 |

Five target pairs failed only at six passes and one failed only at three. None of the five six-pass target misses matched complete cam omission. The two triples starting with 3, 2 accounted for 0/6 wrong at three passes and 6/6 at six across three worlds. The other nine worlds had 3/18 and 2/18 wrong. This subgroup was identified after seeing the results. The control groups contained just two worlds each. The experiment supports a depth effect on particular arithmetic sequences. Neither a general scaling curve nor a ranking by cam activity follows from this panel.

All 11 losses occurred with sufficient information. In five, Luna set the correct dial after seeing the seal reading, when the press had already committed the seal. Subtracting the displayed reading from the target gives the needed dial adjustment at that point. The actions cannot distinguish inattention, forgetting the rule, an arithmetic slip, or successful use of feedback. [PR #20](https://github.com/petmal/NEXUS/pull/20)

## Design note on multi-pass calibration blanks

A candidate hidden-law workshop would send each calibration blank through the same internal passes as the seal and display only its final reading. The player could then learn the hidden settings by comparing experiments on small patterns before predicting the reading for the seal. The configured dial would still enter once at the exit. Changing that dial shifts all candidate readings equally, so it cannot separate two mechanisms that coincide at dial zero.

An offline enumeration used each of the 36 qualified layout and seal-mark configurations, all four mechanisms and the existing three single-mark dies. Each mechanism requires a distinct seal dial in these configurations. The counts below describe which experiments can distinguish the four possibilities.

| Passes for blanks and seal | One blank suffices | A fixed pair suffices, one blank does not | Only an adaptive pair suffices | Even all three dies leave a collision |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 36 | 0 |
| 2 | 0 | 36 | 0 | 0 |
| 3 | 12 | 0 | 0 | 24 |
| 6 | 0 | 30 | 0 | 6 |

Changing the die patterns can recover an experiment-selection challenge at three passes. For the sample layout on seed 472, consider three dies stamping the following fixed patterns in ribs, bands, grooves order. Each table entry is the dial-zero final reading of a hypothetical three-pass blank.

| Pattern | Regime 0, coupling 0 | Regime 0, coupling 1 | Regime 1, coupling 0 | Regime 1, coupling 1 |
|---|---:|---:|---:|---:|
| [2, 0, 0] | 0 | 2 | 2 | 0 |
| [0, 2, 1] | 0 | 4 | 4 | 4 |
| [2, 0, 2] | 0 | 4 | 0 | 0 |

With two blanks, the first pattern splits the four mechanisms into two pairs. A reading of 0 calls for the second pattern and a reading of 2 calls for the third. Each fixed pair of patterns leaves two mechanisms indistinguishable on one branch.

Reusing these three patterns across the 36 existing configurations gives eight where the three-pass blank requires an adaptive pair, 14 where a fixed pair suffices and 14 where one blank suffices. With the same patterns and single-pass blanks, all 36 require only a fixed pair. The eight adaptive cases therefore admit a matched control that keeps the hidden settings, die patterns, seal calculation and blank budget identical and changes only the passes a blank takes. The six-pass trial below uses the same design principle. Its die patterns are assigned to the public layout roles so all eight original target fixtures can participate.

## Luna multi-pass blank experiment

The seal always takes six passes. The player has two blanks, three named dies, one seal and 24 actions. The press manual lists each die's exact mark counts. In the control a blank displays its one-pass output. In the treatment a blank runs six internal passes, including the same cam and mark rotations as the seal, and displays only the final reading. Every piece begins a fresh cycle. The dial is added once at the exit. The mechanism is hidden in both arms.

The [frozen matrix](luna-seal-depth-blanks-matrix.json) uses the eight public layouts and goals from the previous target panel. Each has four physically different hidden mechanisms with indistinguishable initial player inputs. Two mechanisms per layout give the six-pass seal three active exchanges and a consequential cam. The others have zero exchanges or two that cancel. Group labels and predictions are operator-only. Each hidden world runs once in each arm, with arm order counterbalanced over the panel and the target group.

| Seal trajectory | Worlds | One-pass blanks | Six-pass blanks |
|---|---:|---:|---:|
| Three active exchanges, omission changes dial (primary) | 16 | 16 | 16 |
| Zero active exchanges | 8 | 8 | 8 |
| Two exchanges that cancel | 8 | 8 | 8 |
| All | 32 | 32 | 32 |

Only blank depth varies within a pair. Each arm uses the same die patterns, seal arithmetic, goal, hidden settings and action budget. Qualification checks all four mechanisms for each fixture, the initial player surfaces, experimental bounds, a public policy's receipt, and replay. Each mechanism requires a distinct winning seal dial. With one-pass blanks a fixed pair of dies identifies all four mechanisms. With six-pass blanks every fixed pair leaves some ambiguity. Choosing the second experiment in light of the first reading resolves all four. Over equally frequent mechanisms, the best fixed pair with optimal guessing can still win three of four multi-pass games. This comparison measures both predicting a multi-pass blank and choosing an informative experiment. The disclosed PR #20 rate provides historical context.

**Decision rule.** At least 8 wrong first presses in the 16 eligible high-activity multi-pass sessions triggers confirmation on fresh variants. The paired single-pass results show whether multi-pass blanks added failures. Report both directions of discordance and unresolved pairs. Eligibility requires one service attempt, a replay-verified first press and a completed pass/fail harness result. Missing primary observations yield an incomplete decision. A threshold crossing on selected fixtures needs independent confirmation before a stronger-model run.

From a NEXUS checkout, play a three-pass hidden-law sample with multi-pass blanks:

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-blanks
```

To qualify all 64 cells offline and then run the frozen Luna matrix:

```bash
./examples/mindtrial/artifact-transfer-run.sh --depth-blanks-preflight && source "$HOME/MindTrial/.secrets" && MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --depth-blanks
```

The printed output directory contains `depth-preflight.json` with the information bounds and predicted dial per task. Under `luna/depth-blanks/`, `blank-summary.json` contains paired outcomes and separate counts for evidence-supported and ambiguous correct presses, errors with and without decisive readings, preparations that lost the guarantee, and correct dial changes after a wrong seal press. The per-task `readout.json` also records each blank's die, configured dial, output, and still-possible seal dials at that turn. Reasoning tokens cover whole sessions. Keep the private audits and service logs with the operator.

### Deep-blank results

On NEXUS `77b3c0f` and MindTrial v0.27.0, GPT-6 Luna (medium reasoning) crossed the 8/16 primary threshold. All 64 scheduled sessions had one replay-verified first seal press. The 45 physical wins produced 45 accepted receipts. The offline preflight, audit replay and readout reproduced the archived results.

| Wrong first seal presses | One-pass blanks | Six-pass blanks | Wrong only with six | Wrong only with one |
|---|---:|---:|---:|---:|
| Three consequential cam exchanges (primary) | 2/16 | 9/16 | 8 | 1 |
| Zero exchanges | 0/8 | 0/8 | 0 | 0 |
| Two exchanges that cancel | 2/8 | 6/8 | 4 | 0 |
| All | 4/32 | 15/32 | 12 | 1 |

Losses while multiple dials still fit the blank readings rose from 1 to 10. Losses after the evidence fixed a single dial rose from 3 to 5. In all ten ambiguous deep-blank losses, the chosen dial was consistent with at least one remaining mechanism. In 20/32 deep-blank sessions, the first die choice already ruled out a guaranteed win across all possible mechanisms. In six primary sessions Luna committed with a fresh blank and several dials still possible. Four of those presses lost.

In 13 ambiguous deep-blank sessions every observed blank read zero at dial zero. Luna set the dial to the printed goal in 12, winning four. That choice works for the zero mechanism, which helps explain why four of its eight wins had ambiguous evidence. In 9/15 deep-blank losses Luna later set the correct dial. Nine attempted to press the spent seal again, and eight did both. The seal reading itself supplies the correction after commitment. The actions distinguish late corrections from supported first presses but cannot establish whether Luna forgot the procedure.

### Fresh Luna confirmation

The [confirmation matrix](luna-seal-depth-blanks-confirmation-matrix.json) freezes eight new combinations of public layout, seal marks and goal. Each runs all four hidden mechanisms in both arms, for 64 independent Luna medium sessions. Each arm has 16 primary worlds, eight zero-exchange worlds and eight cancellation worlds. The four primary reading triples occur four times each. Arm order is counterbalanced within each group.

Selection used the game predictions before collecting model results. The panel uses six physical layout and seal-mark combinations absent from the deep-blank pilot, with two appearing at a second goal. Each of the eight fixtures has a distinct joint table of one- and six-pass blank readings and winning seal dials across the four mechanisms. Preflight compares those tables with the original fixtures and each other after removing die names. The published die patterns, law, cam, seal depth, blank budget, manual and model settings stay fixed. This tests transfer to fresh instances of the same calibration problem. It does not test transfer to a different experimental procedure.

**Primary decision.** Require 16 complete target pairs, at least eight wrong first seal presses with six-pass blanks, and more pairs wrong only with six than wrong only with one. A missing, retried or unverified target arm prevents confirmation. Report a threshold crossing without a paired increase separately. A confirmed result qualifies this frozen panel for a later stronger-model comparison.

To reproduce the frozen confirmation run:

```bash
./examples/mindtrial/artifact-transfer-run.sh --depth-blanks-confirmation-preflight && source "$HOME/MindTrial/.secrets" && MINDTRIAL_DIR="$HOME/MindTrial" ./examples/mindtrial/artifact-transfer-run.sh --depth-blanks-confirmation
```

In the live run's printed output directory, `luna/depth-blanks-confirmation/blank-summary.json` records the paired counts and `target_six_pass_decision`. Keep the live output directory for audit and analysis.

An [offline depth comparison and proposed model screen](research/deep-blank-depth-feasibility.md) enumerates seven through nine passes with the same dies and identifies four confirmation fixtures for a shorter cross-model comparison.

Luna met the confirmation rule. On 16 fresh primary pairs, it made five wrong first presses with one-pass blanks and eight with six-pass blanks. Five worlds failed only with six passes and two only with one. Across all groups the counts were 8/32 and 14/32. All 64 sessions produced a verified first press, and all 42 correct presses earned accepted receipts. With six-pass blanks, 12 of the 14 misses occurred while multiple settings still fit the evidence. The [cross-model protocol and matched Luna results](research/deep-blank-model-screen.md) give the baseline for the selected four fixtures.
