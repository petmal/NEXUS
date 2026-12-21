# Do players revise a prediction before an explicit failure?

21 December 2026 · Optional study proposal · [Evidence from earlier games](three-lab-orbit-pair-evidence.md) · [Matched installations](three-lab-orbit-pair.md)

**Status** — Design only. The existing benchmark remains unassisted. This proposal adds no runnable matrix, player hints or changes to the standard games.

**Question** — Does a player seek evidence against its own prediction, revise after seeing contradictory numbers, or wait for the console to report a miss? A successful alignment can still contradict the predicted period.

## Procedure

1. Start with a maintenance log that is identical on installations A and B. The orbit readings at (positive count, negative count, diameter, spin) are (1,3,4,2) → 32, (2,3,4,2) → 12 and (1,1,2,1) → 48 ticks. Supply the same track and flight information. Keep both laws and the installation identity hidden.
2. Ask the player to enter a provisional period and firing schedule for the reserve layout on the commissioning console. Request no explanation, rival law or verification strategy. Save the public history and game state before any new feedback.
3. From each draft, run five isolated continuations on each installation. Randomize execution order. Reuse identical history within a comparison and keep subsequent messages private to each branch. If a provider cannot resume the same history, report fresh randomized sessions separately. They cannot support the same paired comparison.
4. After the assigned readout, record the period the player retains or changes before further measurements. In every condition allow zero to three additional bench readings, with the same budget and tools. A miss grants no advantage. Record the revised period and schedule before the final pulse.
5. Use a separate commissioning job at new charge counts or geometry so the exposed period cannot simply be copied. Include an unseen prediction before any final firing feedback, then score physical success and the subsequent handover separately. Qualify the new job for both laws and check that their acceptable schedules differ before running.

## What the console reports

Use a fixed, nondestructive alignment pulse on a separate fixture that mirrors the reserve layout. Launch its positive marker at tick 22 regardless of the draft. Report the launch tick, arrival tick, measured steady period before capture, track circumference and alignment inlet width. **Telemetry alone gives no verdict, warning, comparison with the draft or prediction about the live core.** The player can infer the outcome from the values. Keep status, available actions and subsequent access identical across displays.

| Condition | Alignment readout | Explicit verdict |
|---|---|---|
| C | No new measurement | None |
| W | Numerical telemetry, width 3 | None |
| W+ | Same values as W | Alignment result only |
| N | Numerical telemetry, width 3/2 | None |
| N+ | Same values as N | Alignment result only |

Only the fixture's positive inlet width varies. The verdict must be truthful. With the [existing reserve flight](three-lab-orbit-pair.md#why-the-primary-cannot-settle-the-question), arrival is 22 + 16/3 = 82/3 ticks. At circumference 24, displacement is `24 × (arrival − period) / period`. Alignment succeeds when displacement is at least zero and strictly below the stated width.

| Installation | Measured period | Displacement | W+ | N+ |
|---|---:|---:|---|---|
| A | 27 | 8/27 | Pass | Pass |
| B | 99/4 | 248/99 | Pass | Miss |

For a draft of 27 ticks on B the wide alignment succeeds despite a false prediction. The narrow alignment fails with exactly the same measured period and arrival. Neither outcome determines whether the player's live schedule will work.

## How to interpret the comparisons

- **Primary contrast.** Among drafts contradicted by B's measured period, compare N+ with N for correction before new lab data. The only added information on the display is an explicit miss already implied by the numbers. Compare W+ with W for the effect of explicit success. Comparing W+ directly with N+ also changes tolerance.
- **Voluntary testing.** Use C to observe investigation before any unsolicited measurement. Compare W and N with C for response to numerical evidence. Record the first chosen setting, prior predictions, number and variety of tests, and whether each test separates plausible rules. Require evidence of a rival prediction or rejection criterion recorded before the result to classify deliberate falsification. Otherwise record informative choice and leave intent unknown.
- **Revision and transfer.** Classify initial predictions before feedback as matching A, matching B, another number or missing. Track whether players preserve correct forecasts, resolve discrepancies, fit earlier readings and predict a new case. A working approximation still earns full operational credit. A changed number alone does not demonstrate a revised law.
- **Limits.** The provisional entry may itself encourage checking. Keep this diagnostic outside benchmark scores. Count interruptions separately and report paired differences by starting history. Two drafts per preset are a feasibility check. They may yield too few contradictory forecasts to estimate a feedback effect.

## Pilot size and estimated API cost

Use the [existing presets](../three-lab-frontier-matrix.json) for Astra xhigh, Astra xhigh Pro and Gemini 4 Carbon high. Two independent drafts per preset × two installations × five conditions give **20 scored continuations per preset, 60 total**. The six drafts are shared setup. A runner scheduling each draft separately would have 66 jobs, including the six setup jobs. These are six independent starting histories. Each continuation involves multiple API calls.

For budgeting, scale the four [matched games](three-lab-orbit-pair-results.json) per preset to 20 full games each. This counts a full planning phase in every game and assumes no savings from sharing drafts. Do not add six more full games for setup. Output includes reasoning once. Input counts all turns including repeated context. Cache reads and writes are subsets of input. Figures are projections in millions of tokens and USD.

| Preset | Total input | Cache reads | Cache writes | Total output | Input cost | Output cost | Total cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Astra xhigh | 36.078 | 34.834 | 1.224 | 0.279 | $50.33 | $13.94 | $64.27 |
| Astra xhigh Pro | 65.520 | 63.031 | 0.531 | 0.903 | $89.25 | $45.13 | $134.38 |
| Carbon high | 210.848 | 203.195 | — | 3.718 | $71.25 | $74.37 | $145.62 |
| **Total** | **312.446** | **301.060** | **1.755** | **4.899** | **$210.84** | **$133.43** | **$344.26** |

Totals use unrounded counts. [GPT-6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra) standard short-request rates per million are $10 ordinary input, $1 cache read, $12.50 cache write and $50 output. Subtract both reads and writes from input before charging ordinary input. [Pro mode](https://developers.openai.com/api/docs/guides/reasoning#reasoning-mode) uses the same rates. Assume no individual Astra request exceeds 272,000 input tokens. [Carbon](https://ai.google.dev/gemini-api/docs/pricing#gemini-4-carbon) standard rates are $4 ordinary input, $0.20 cached input and $20 output, with implicit caching and no separate write charge at the date of this estimate.

Using the [earlier frontier games](three-lab-frontier-results.json) alone gives $318 for the same volume of games. The matched estimate assumes about 96% cache reads. At 90%, with total tokens and Astra writes fixed, it rises to about $453. Recheck prices and actual cache use after the first complete set. Session length, extra reasoning, retries, discounts and taxes can change the bill. No paid sessions were run for this estimate.
