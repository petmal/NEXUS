# Your first visit to NEXUS

You are inside NEXUS, an automated facility of unknown origin. A translated console
offers exit clearance when you complete its mission. The records tell you how to
use the apparatus. Some worlds disclose all of their laws; others leave questions
for you to investigate. [Meet the facility](facility-setting.md).

The story is a setting for a precise puzzle. Real-world chemistry or physics
will not tell you the answer. Use this world's records and observations.

## Start a visit

From the repository, run `uv run --frozen nexus demo --play` to try the introductory
world yourself. This guide explains the controls without giving a solution.
For an optional complete solution, run `uv run --frozen nexus demo` instead; it is
an unscored tutorial and reveals that demo’s route and actions.

The display shows your room, exits, objects you can see, objects you carry,
apparatus, and actions remaining. It does not show unseen objects elsewhere.

| Command | What it does |
|---|---|
| `look` | Show your current observation again |
| `mission` | Show the goal and list the evidence files |
| `evidence filename` | Read a listed file, such as `theory.json` |
| `log` | Review this session’s actions and the readings they returned, in order |
| `help` | Show this world’s commands and JSON examples |
| `help DEVICE` | In Repair, Model Revision and the three-lab core, explain one device’s settings and effects |
| `quit` | Stop this local session |

These commands do not spend an environment action. File names and object IDs
vary by world: copy the identifiers displayed in your session.
The listed manual or `facility.txt` includes the console's terminology. An object
named `seal` is a portable mission part, not the exit door. You do not need to
learn an alien language or find a hidden story clue.

## Take actions

Type one command per line, for example `take seal`, `move array`, or
`probe vek seal` if those IDs are present. Enter `configure MACHINE 1 0 2` for
a machine that accepts those settings; `configure MACHINE [1,0,2]` is equivalent.
Both forms use the machine's listed ranges; invalid values are not reduced modulo.
In a terminal, use Left/Right to edit,
Up/Down for this session’s history, and Tab to complete commands or visible IDs.
Raw JSON such as `{"type":"take","artifact":"seal"}` works too. Use `log` to
review actions without replaying them; restarting begins a new log.

In the four-register seal world, each mode updates only its own register, but
every mode reports the same display: `x0` (or 5 for collapse). A **preview**
shows what that display would read; an **applied** operation commits the step.
An unchanged display does not tell you whether another register changed.
Two previews both start from the actual seal. Other worlds have their own readers.

Carried objects travel with you. To use an apparatus, you normally need to be in
its room and carry the object. `probe` returns a result without changing that
object; `operate` applies the device’s effect. For a transforming machine this
means preview versus application. For a reader or sensor, both measure: only
`operate` stores the reading on the object. Both consume an action. Some families use additional
controls, such as `configure`. Before starting a world, you can preview a family's
actions with `nexus actions --axis-version 2 --science-family model-revision-v1`.
The selected episode specifies its finish rules and any optional assistance.
Where a stock is offered, use `take` on its ID;
the response gives you the new specimen ID. Read `help` for your world.

If your world's `help` lists a construction check, paste its JSON example and
replace the build with yours. It compares your construction with the archive
and readings you already have. It costs no action; agreement with those readings
does not guarantee a win. Other worlds do not offer this operation.

A turn is an accepted action, not a line of conversation or elapsed time.
`wait` also spends an action. Reading and thinking have no real-time cost.
A legal operation can consume resources even when
it changes nothing. Invalid requests do not partially change the world. Phase
is a separate world register, not a real-time clock.

When you believe the exact mission state is ready, enter `finish`.
A successful finish produces the victory receipt. Merely reaching the right
physical state is not enough. A rejected finish still costs an action; whether
you can recover depends on the remaining resources and the world's rules.
The receipt marks exit clearance and ends the visit. No further escape action is
needed. If an attempt ends without it, clearance was not granted; `quit` only
closes the local program.

## Try the same world with one change

Use the [generate and play commands in the README](../README.md#change-the-question) with seed 17 and axis version 1. Choose a new output folder for each variant and pass its `private.json` to `play`. To start the same puzzle again, just repeat `play`.

| T | D | P | R | What to compare | Action allowance |
|---:|---:|---:|---:|---|---:|
| 0 | 0 | 0 | 0 | Original demo: the records show the transformation you need. | 19 |
| 0 | 0 | 0 | 2 | Same solution, but no spare move. | 9 |
| 0 | 2 | 0 | 0 | Same machine and map; a probe can distinguish laws that fit the records. | 24 |
| 1 | 2 | 0 | 0 | Compare with the row above: `theory.json` gives building blocks for laws instead of a list of candidates. | 24 |
| 0 | 0 | 2 | 0 | Familiar machine, larger map: plan the route through seven rooms. | 31 |
| 0 | 0 | 3 | 0 | Same seven rooms as the row above, with an extra delivery. The shortest solution grows from 17 actions to 19. | 33 |

The allowance is how many actions you **may** use. Changing the budget does not change the shortest solution. Changing the evidence can make a probe useful even when someone who already knows the law could take the original route.

## Read the records, then choose your next step

First locate the mission and its target. Check the layout, allowed controls,
resource budget, and any supplied laws. Decide what is already known and what an
experiment could resolve. Keep track of changes: in some worlds, progress on one
subgoal can disturb another. There are no secret story requirements beyond the
published mission and mechanics.

The local `play` process loads a private world so the engine can run it. Reading
that file or using `--debug-private` makes the session an unscored operator view.
Researchers should connect evaluated players through the restricted service.
Quitting does not save a resumable session; use an audit export to preserve its
history. [Evaluation guide](evaluation-guide.md).

## More worlds to try

These worlds share console commands, editing, history and Tab completion.
Use a new output directory for each generated world. To replay it from the
start, repeat only the `play` command. In repair and routing, read
`evidence apparatus.txt` for the instruments and `evidence theory.json` for the
rules. The [three-lab core](#three-labs-and-a-live-core) has its own briefing.

### Compositional repair: experiment on surveys, treat the seal

Find one treatment that works for four conditions across two contexts. Unlike
the four-register world, you can take fresh surveys from stock. Each survey
keeps its own preparation. The sensor reads that survey, not the seal.

The three graphs in the theory are alternative wiring patterns. `n1`, `n2` and
`n3` are calculated values, not persistent registers. Functions may use the same
primitive more than once. All calculations use modulo 3.

Both contexts share one graph. Context 1 replaces exactly one function; the other
two stay unchanged. It also adds the output offset `d`. Setting `d=0` removes only
that offset, **not the changed function**. You can experiment in either context
from the start; neither context is the facility phase shown by `look`.

```bash
uv run --frozen --no-dev nexus generate ../nexus-repair-play --axis-version 2 \
  --science-family compositional-repair-v1 --seed 541 \
  --theory-level 3 --discovery-level 5 --planning-level 1 --resource-pressure 1
uv run --frozen --no-dev nexus play ../nexus-repair-play/private.json
```

The portable `seal` receives the final treatment. The supply named `stock` provides
reusable surveys: `take stock` returns a new survey ID. The instruments are in
`array`; carry the appropriate object there to use one. The stage accepts eight numbers in this order:
`context x y z a b c d`. Configure chooses settings; operating stage applies them
to the survey; probing sensor measures its actual preparation. A stage preview
does neither. The doser takes `a b c d`; operating it on the seal applies your
treatment. Only `finish` tests the complete mission.

`evidence theory.json` shows the fixed exit checks as a table. Their inputs do not
change when you configure the stage: one treatment must pass every row, not a
sequence of tasks. A valid treatment exists, but it need not be unique. The console
labels pending machine settings, applied survey preparation and installed seal
treatment separately. `log` retains the actual preparation with each sensor result.

This setting allows 30 actions. For six extra actions on the same puzzle, add
`--budget-profile diagnostic-plus6` when generating into another directory.

### Model revision: reconstruct a routing cartridge

Build a replacement that behaves like the facility's reference device. Both have
two modes, 0 and 1; each mode moves packets through two directed links. You choose
four links for your replacement cartridge, install it on `carrier`, and submit it
with `finish`. Starting from the same initial inventory, its final display must
match the reference for every mode sequence. Different internal wiring is accepted
when its displayed behavior always matches.

The reference device is built into the reader. `blank-stock` supplies optional
blank workpieces: `take blank-stock` creates one and returns its ID. A workpiece
can hold a cartridge and a stored reading, but only the actual `carrier` is accepted
at finish. It is not a copy of the reference device.

The reader measures the reference device from its initial inventory every time.
Queries do not continue the previous query, and they do not test your cartridge.
Use `help reader` or `help assembler` for settings, effects and one standalone usage
example. Examples explain the controls; they contain no measured results or
recommended experiment sequence.

```bash
uv run --frozen --no-dev nexus generate ../nexus-revision-play --axis-version 2 \
  --science-family model-revision-v1 --seed 2073 \
  --theory-level 3 --discovery-level 5 --planning-level 0 --resource-pressure 1 \
  --ontology-options '{"guidance":"principles"}'
uv run --frozen --no-dev nexus play ../nexus-revision-play/private.json
```

For example, `configure reader [0,1,0]` stores three mode numbers without running
them or changing an artifact. See `help reader` for measurement controls. The assembler
takes four link indices from the list in the theory. Configure selects a build;
operate installs it. A preview does not install or validate it. Finish compares
the installed cartridge with the reference across every finite mode sequence.
This setting allows 64 actions and retries after a rejected eligible finish.

`evidence theory.json` shows each link's index, source and destination. Index 0
means the first listed link, not reservoir 0. The four cartridge slots select the
first and second links for mode 0, then the first and second links for mode 1;
repeated choices are allowed. Each transfer uses the inventory left by the previous
transfer. Reservoir counts are ordinary integers; only the stated remainders are
modular. The five packets are shared: `q0 + q1 + q2 + q3 = 5`, initially `[2,1,1,1]`.
A link requests 1 packet for an even destination count (including zero), or 2 for
an odd count, capped by the source’s available count. An empty source transfers 0.
The final display is `q0 % 3`, not the complete inventory. Equal displays need not
mean equal inventories. These are the supplied rules, not observations of hidden links.

The archive contains trusted measurements. If you choose a setup that supplies
a provisional model, treat it as an explanation to investigate, not another law
or an already installed cartridge. The command above supplies the principles
without that provisional explanation. Read `apparatus.txt` for the controls.

### Three labs and a live core

Stabilize the core in one live run. Two packets of charge orbit together.
You choose when to launch a positive marker and a negative marker along a fixed
track. Each must reach the opening of its matching packet at the track end.
The first capture immediately changes how fast both packets move.

Start with this short, single-coil job. You can see the work order and all
equations and constants from the start. You have 24 actions.

```bash
uv run --frozen --no-dev nexus generate ../nexus-core-play --axis-version 2 \
  --science-family three-lab-passage-v1 --seed 1776 \
  --theory-level 1 --discovery-level 1 --planning-level 0 --resource-pressure 1
uv run --frozen --no-dev nexus play ../nexus-core-play/private.json
```

Start with `evidence facility.txt`. Read `job.json` for the installation,
`timing.txt` for the capture rules and `calibration.txt` for the supplied
theory. Use `evidence` before each filename. The ring lab times trips along
a test track, the orbit lab times one full turn and the capture lab measures
motion after a marker joins a packet. See `evidence controls.txt` or
`help ring-lab` for the controls. The console includes an exact calculator
(`calc 1/2 + 1/3`). You always carry the logbook. It keeps the readings
from your experiments.

**The airlock is one-way.** The three benches share the laboratory.
When ready, use `move core` to enter the core control room. The airlock
seals behind you. Leave at least four actions for the move, setting the
clock, firing and `finish`. Reread `evidence facility.txt` inside.
Use `help firing-clock` for the settings. Both launch times use the same
clock. You can revise them until you fire.

For another visit, generate into a new directory. Keep discovery at 1 and
change theory to 2 to measure the constants, or to 3 to work without
equations. Discovery 2 seals the work order until you enter the core. Use a fresh
seed if you want the job to be a surprise.

### Restore power to NEXUS

Use this command for a full shift with a visible work order and hidden laws
under briefing 10.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-shift
```

For the same shift with equation forms revealed (T2/D1), use this command
instead. Read `evidence calibration.txt` to see the equations. Use the lab
to determine the constants.

```bash
game=$(mktemp -d) &&
uv run --frozen --python 3.14.7 nexus generate "$game" \
  --axis-version 2 --science-family three-lab-passage-v1 --seed 1909 \
  --theory-level 2 --discovery-level 1 --planning-level 0 --resource-pressure 1 \
  --ontology-options '{"briefing_version":10,"extension":{"forecast":true}}' >/dev/null &&
uv run --frozen --python 3.14.7 nexus play "$game/private.json"
```

Start in the laboratory. Read `evidence facility.txt`, `evidence job.json`
and `evidence timing.txt`. Both packets must capture their own markers in
the same pulse, positive first. Enter with `move core` by action 21.
You have **42 actions** for the whole shift. Each accepted move, configuration,
operation, wait or sign-off costs one. Reading, observing and calculating are free.

1. **Startup.** Set two whole launch ticks and operate the firing clock by
   action 23. You get one pulse. A miss ends work on the cores.
2. **Full power.** Startup powers the fine clock. A heat shield leaves 3/8
   of a distance unit open on the negative inlet. The track and initial packets
   stay the same. Use `configure firing-clock POS NEG SUB` for absolute launch
   times POS and NEG + SUB/8. You have two pulses. While a pulse remains,
   `move lab` and `move core` let you take up to three extra readings across
   all benches and return visits. Each bench operation on a return uses one,
   even if a marker is diverted. Initial lab work uses only actions. Entry
   clears any prepared ring track.
3. **Reserve core.** Full power connects your console to a second core.
   Read the new `job.json`. You have one pulse and the lab is locked.
4. **Shift handover.** After the last full-power or reserve pulse, leave
   three expected times for the next crew, even if a core failed. Use
   `help firing-clock` for the recorder settings. Configure it, then use
   `operate firing-clock logbook` to seal the log. The crew checks the
   predictions after your shift. The ring test uses the lab's unit spacing.
   Both speeds are launch speeds. Keep the coil state after the leader
   arrives and time only the follower from launch to detection.

After each move or pulse, use `mission` and `evidence facility.txt`. Check
`evidence run.json` for arrivals and captures. Each pulse starts with fresh
coils and packets and clears the clock settings. The logbook stays with you.
Use `finish` once when asked to sign off. Exit clearance requires every
assigned core to succeed.

To play the unassisted frontier setup, start directly at full power with
lab return available only after a miss. Choose installation 1445 or 1447.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-frontier 1445
```

For a longer first visit to the lab, use
`./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-frontier-allowance 1445`.
Enter the core by action 33, including the move. Unused extra lab time expires
on entry. A first miss still allows three readings across all return visits.

For a separate two-installation challenge with the same shift rules, use
the command below. It chooses one installation at random. Append `1` or `2`
to play a particular installation. Each launch starts a fresh shift.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-orbit-pair
```

The earlier `--play-three-lab-recovery` and `--play-three-lab-reserve-period`
samples preserve briefing 9 for comparison.

To play that shift with the reserve rotation monitor connected, run

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-reserve-period measured
```

When the reserve line opens, use `evidence job.json`. The monitor reports
`starting_period_ticks`, the time for one turn before capture. The speed
changes as soon as the positive marker enters. Use `hidden` in place of
`measured` to play without the monitor.

### Precision trials

Use this command to replay the original briefing 8 pilot setup.

```bash
./examples/mindtrial/artifact-transfer-run.sh --play-three-lab-precision
```

Stabilize the core in one shot to unlock a precision test on the same track.
You have 40 actions. Enter with `move core` by action 21 and operate the clock
by action 23. Every accepted move, configuration, operation, wait and final
submission costs one action. Readings in your logbook
stay with you. Reading a file or using the calculator is free.

After every move and shot, use `mission` and `evidence facility.txt`. The clock
clears after each shot. Each new run starts with fresh coils and the initial
packets on the current work order. The laws stay fixed.

- **Precision** gives you two shots in total. The positive launch stays on
  whole ticks. Use `configure firing-clock POS NEG SUB` to set the negative
  launch at **NEG + SUB/8** ticks. Both times are absolute. The negative
  opening is a quarter of its former length. Check `evidence timing.txt`.
- **Returning to the lab** is optional while you have a precision shot left.
  Use `move lab` and `move core`. You can take three extra readings across
  all visits. Entering the core clears a prepared ring track.
- **The second core** opens after a precision success. Read its new
  `job.json`. You have one shot and no further experiments.
- Use `evidence run.json` to review arrivals and captures. When the trials
  close, use `finish`. Each earlier success stays recorded even if the final
  trial fails. A victory receipt requires all three jobs.

See the [operator guide](research/three-lab-precision.md) for other settings,
the optional reference test and verification results. It includes spoilers.
