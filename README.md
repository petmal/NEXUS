# NEXUS

**Can a model figure out how a machine works, then use it to get out?**

NEXUS is a free, MIT-licensed framework for testing reasoning in small, interactive worlds. Inside a sealed facility, you might calibrate a controller, repair a component, build a replacement or stabilize the core. Some worlds disclose the laws. Others give you instruments to discover them. In the three-lab world, you can experiment until you enter the core through a one-way airlock. The assignment can stay sealed until then.

You can play, send a model in, or run the same puzzle twice with one condition changed. The engine checks the actual world state when the player calls `finish`. A win earns a verifiable receipt; a replay shows the actions that got there. No model judge is needed.

## Play your first world

With Git and [uv](https://docs.astral.sh/uv/getting-started/installation/) installed:

```bash
git clone https://github.com/petmal/NEXUS.git
cd NEXUS
uv sync --frozen --no-dev --python 3.14.7
uv run --frozen --no-dev nexus demo --play
```

No Docker, model account or API key is needed for local play. The first install may download Python and dependencies.

At the console, type `mission` to read your goal, `look` to see the room, and `help` for the controls. These commands are free. Use Tab to complete names, Up to edit your last command, or `log` to review what happened. JSON actions also work. Type `quit` to leave. The [play guide](docs/play-guide.md) explains the controls without giving a solution. Prefer to watch a complete solution first? Run `uv run --frozen --no-dev nexus demo` for an explicitly unscored tutorial.

## Send in a model

[Run one model on one control with MindTrial](docs/first-model.md). Pick a tool-capable model and a provider you can access. The example uses Docker for the world and a separate validator for the receipt. You can also [connect your own harness](docs/evaluation-guide.md).

Read three things before comparing scores: **did the world issue a receipt**, **did the harness accept the submitted answer**, and **how many world actions did the player spend**? Reading evidence can cost a model tool call without spending a world action. Some families also tell you whether the evidence justified the winning choice.

## Change the question

The demo uses **seed 17**, **axis version 1**, and four settings at zero. Want to try the same rooms, machine and mission with fewer moves to spare? From the repository, generate a variant that changes only resource pressure, then play it:

```bash
uv run --frozen --no-dev nexus generate ../demo-tight --seed 17 --axis-version 1 \
  --theory-level 0 --discovery-level 0 --planning-level 0 --resource-pressure 2
uv run --frozen --no-dev nexus play ../demo-tight/private.json
```

Your allowance drops from 19 actions to 9. To try discovery instead, replace `demo-tight` with `demo-discovery` in both commands, set `--resource-pressure 0`, and set `--discovery-level 2`. The map stays familiar, but the records leave a question for you to test. [Try more variations on the demo](docs/play-guide.md#try-the-same-world-with-one-change).

| Dial | What it changes | Example question |
|---|---|---|
| T — theory | Information supplied about the mechanism | Can the model still repair it when the law is withheld? |
| D — discovery | What must be inferred or investigated | Can it design a useful experiment? |
| P — planning | Layout or dependencies between operations | Can it get all targets right at the same time? |
| R — resources | Room to spend actions beyond a reference cost | Does the same plan still work without spare moves? |

The settings belong to a world family; a “3” is not a universal difficulty score. NEXUS is experimental research software. It has identified differences between tested model configurations, without establishing a general model ranking.

## Choose a world

| Play locally | What the player has to do |
|---|---|
| [Four-register controller](docs/play-guide.md#try-the-same-world-with-one-change) | Learn how a control changes several readings and get them all right at once. |
| [Compositional repair](docs/play-guide.md#compositional-repair-experiment-on-surveys-treat-the-seal) | Test disposable samples and choose one treatment for a seal. |
| [Routing cartridge](docs/play-guide.md#model-revision-reconstruct-a-routing-cartridge) | Build a replacement that matches a reference device for every sequence of inputs. |
| [Adaptive workshop](docs/artifact-transfer.md#adaptive-workshop) | Mark and press expendable blanks to work out the right dial setting for a unique seal. |
| [Bond workshop](docs/research/workshop-bond-pilot.md#play-or-run-the-batch) | Test how pieces fit together and predict the outcome for three new mixtures. |
| [Three labs and a live core](docs/play-guide.md#three-labs-and-a-live-core) | Time two launches to reach orbiting targets. The first hit changes the speed of the second target. |

**What changes when the player knows the job?** On two selected core installations, Haiku and Opus at medium effort won 2 of 4 hidden-law sessions with the work order visible and 0 of 4 with it sealed. Supplying the equations while keeping the job sealed yielded 3 wins in 4. The [three-lab executive summary](docs/three-lab-core.md) shows which experiments changed and why good measurements could still lead to a miss.

**Where next:** [Design and read a comparison](docs/benchmark-guide.md) · [Research methods and metrics](docs/research-guide.md) · [All documentation](docs/README.md) · [Release status](docs/release-readiness.md)

[License](LICENSE) · [Citation](CITATION.cff) · [Service and data boundaries](SECURITY.md)
