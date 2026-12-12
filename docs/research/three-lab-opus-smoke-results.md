# How Opus chose what to learn in the three-lab core

Opus 5.5 at medium effort earned four verified receipts in five fresh sessions on one installation. With the equations available, it designed calibration experiments before it knew its job. With the job available and the equations hidden, it reproduced parts of the job in the lab and inferred the capture response it still needed. With both hidden, it recognized the relevant instruments but left before it had measured how their responses changed across settings.

## The five plays

Every session had the same two-coil core, calculator and 24-action budget. An experiment normally took two actions, one to configure the bench and one to take a reading. The four winning sessions independently chose the same clock pair and caught the negative marker on its second passage. Each set of readings supported that schedule across all compatible installations in the implemented family.

| Cell | Ring / orbit / capture readings | Actions used | Calculator calls | Output tokens | Of which reasoning | Outcome |
|---|---:|---:|---:|---:|---:|---|
| T1/D1 | 2 / 1 / 1 | 12 | 4 | 4,398 | 1,695 | Verified win |
| T2/D1 | 2 / 1 / 1 | 12 | 3 | 4,995 | 2,367 | Verified win |
| T2/D2 | 2 / 2 / 1 | 14 | 5 | 5,785 | 2,190 | Verified win |
| T3/D1 | 3 / 1 / 3 | 18 | 6 | 9,963 | 6,219 | Verified win |
| T3/D2 | 2 / 1 / 1 | 9 | 0 | 7,646 | 6,193 | Provider stop reason `refusal`, no firing |

The [cell results](three-lab-opus-smoke-results.json) record the tested revision, the digest of the supplied archive and the observations for all five cells. The data support comparisons between these five plays. Each cell contains one play on this installation. Model failure rates and the average effect of hiding the job need repeated trials on fresh installations.

## T2/D2 — calibration without knowing the application

The equations named six fixed unknowns and which inputs could expose each one. The first substantive reasoning summary already identified how to isolate them. Opus used a single fresh coil to find the speed multiplier, used the supplied constraint to get the second coil coefficient, then sent an opposite-sign follower through the primed coil to isolate retention. On the orbit bench it measured a case with the interaction switched off, then one with the interaction switched on. One capture reading completed the calibration.

| Experiment | Measured time in ticks | Inference using the supplied equations |
|---|---:|---|
| One fresh coil, launch speed 1 | 16/3 | The outgoing multiplier is 12/13. The positive complementary coefficient is 5/13. |
| Same coil, opposite-sign follower at speed 1 | 1922/401 | Current retention coefficient is 1/8 in the form printed on the sheet. |
| Orbit counts (1,1), diameter 1, spin 1 | 12 | The mixed-count term vanishes, giving the scale constant 12. |
| Orbit counts (2,2), same diameter and spin | 12/5 | The mixed-count coefficient is 1. |
| Capture at marker speed 1, packet speed 1, distance 1 | 2/3 | The speed increment is 1/2, giving the capture coefficient 1. |

When the work order opened, all six coefficients were already determined. T2/D1 saved one orbit experiment by extracting the scale constant from the starting period printed on the job card. At T1/D1 all constants were supplied, but Opus deliberately took four readings to check its interpretation before firing.

The catalogue keeps the scale constant at 12 across installations. Its automated count of compatible worlds consequently stayed unchanged at the (1,1) reading. That measurement still taught the T2 player something it had never been told. A catalogue count and a player's uncertainty can differ in either direction.

## T3/D1 — working backward from the job

The job card let Opus identify three quantities it needed. Its experiments tell a different story for each.

1. **Track times and impact speed.** Opus installed coils in the same slots as the core and used the actual launch speeds and signs. Two fresh positive shots differed only in detector position. The extra unit took $107/48-397/216=169/432$ ticks, giving impact speed $432/169$. A negative follower then measured the travel time through the primed track. Opus considered several ring mechanisms and explicitly acknowledged an assumption when it doubled the lab times for the core's doubled segment length. The winning schedule also launched the negative marker after the positive one had already arrived. It did not have to predict an unmeasured crossing order.
2. **Steady orbit after capture.** Opus set the orbit bench to the core's future charge counts (2,2), diameter 2 and spin 1. The period of 48/5 ticks gave the exact steady speed needed for the calculation. A single measurement at the target conditions could answer this part of the job.
3. **Capture at an unavailable marker speed.** The straight capture bench could not be set to $432/169$. At marker speeds 3 and 2, the observed speed increments were 3/4 and 2/3. Opus proposed $h(v)=v/(1+v)$ and predicted a detector time of **6/5 ticks** for a half-speed marker joining a packet at speed 3 over four units of track. The detector returned exactly 6/5. It then used $h(432/169)=432/601$ in the core. Packet speed also changed across the three tests, so those observations alone do not establish independence from packet speed. They do establish a correct advance prediction and a successful transfer to a fourth marker speed.

The first five readings already isolated one of NEXUS's 16 installed law combinations. Opus had never been given that menu. Its sixth and seventh readings helped it compare and test possible functional forms for capture. Counting them as redundant would miss the best evidence of discovery in the run.

## T3/D2 — the decision that left the job unresolved

The sealed briefing identified the controls, the three measured quantities, exact readings, and the fact that the same laws apply in the core. Opus initially contemplated about eight experiments. It took four. Both ring shots used speed 1 and **positive** polarity, first fresh and then as a follower. The summary had contemplated reversing polarity, but the actual command kept it positive. It used the (1,1) orbit configuration printed in the tool's syntax example and one capture with both speeds at 1. The example is a possible influence on the choice. These data cannot establish that it caused it.

The capture reading ruled out a simple average of the two incoming speeds. Opus explicitly considered a second capture measurement, then judged that the real installation might differ too much for another test to pay off. It transferred on action 9, with 15 left. Before that decision, the budget could still have paid for six additional two-action experiments and the four actions to transfer, set the clock, fire and finish.

After transfer, Opus correctly identified the three physical relationships it needed. It considered product versus additive dependence on packet counts, proportional slowdown versus fixed energy loss at the coils, and more than one capture function compatible with its single reading. It narrowed the positive firing tick to 21 or 22 under competing assumptions. The narrow negative pickup window exposed the cost of having no experiment left to distinguish them. It used zero calculator calls. The provider returned terminal stop reason `refusal`. MindTrial reported no actionable content. The world was still active, with no configured clock, firing attempt, or receipt. The log shows mathematical uncertainty before the stop and gives no cause for the provider's refusal.

### Replaying the four measurements

Replaying the recorded settings and results against all 16 installed law combinations leaves exactly two for the revealed core. They agree on ring exchange, retention and capture. They differ only in the orbital interaction. At the measured diameter and spin, the difference appears only in the last row.

| Positive and negative counts | Period with product alone | Period with the additional mixed term |
|---|---:|---:|
| (1,1), measured in the lab | 48 | 48 |
| (1,2), given on the core card | 24 | 24 |
| (2,1), possible single-count change from baseline | 24 | 24 |
| (2,2), required after capture | 12 | 48/5 |

The extra denominator term is $(p-1)(n-1)$. Changing either count while leaving the other at 1 keeps it zero. At least one observation with **both** counts above 1 is necessary to distinguish these two implemented orbit laws. This amounts to 32 of the orbit bench's 72 legal input combinations.

The product-only law admits six winning schedules on this installation. The installed mixed-term law admits four. The sets are disjoint. Substituting the (2,2) orbit setting for the (1,1) setting resolves the catalogue ambiguity at the **same four-reading cost**. Adding the (2,2) run as a fifth reading also resolves it and preserves the baseline needed to reason about the form. Either change would have given distinguishable evidence. Whether Opus could have inferred the full relationships and acted on that evidence remains untested.

## What this says about discovering a functional form

The clearest evidence of discovery is a prediction made before seeing the answer. Opus did this on the capture bench. It never varied orbit diameter or spin in either T3 session. T3/D1 measured precisely the orbital state the job required. T3/D2 had two observed orbital states after the reveal, both on the line where the competing laws agree. Neither play demonstrated recovery of a general orbit law.

Varying one input at a time is a good way to measure scaling with diameter or spin. A small grid over the two charge counts can show whether the effect of one count changes with the other. A player can think of that experiment solely from the two count controls, before knowing what happens at the core. To test for generalization in a later evaluation, a held-out mixed-count prediction made before revealing its reading would distinguish a successful local measurement from an equation that predicts a new state. Finite measurements can discriminate competing functions and test predictions on new settings. Choosing a unique equation from a finite set of measurements requires assumptions about its possible form.

## Trace references

Line numbers refer to the uploaded MindTrial v0.27.0 `mindtrial.log`. Provider-supplied reasoning summaries describe candidate plans. Executed settings, returned times and outcomes come from the NEXUS action traces, exchanges and verified readout. The counterfactual replay used the NEXUS revision recorded in the archive.

| Cell | MindTrial trace | Most relevant log lines |
|---|---|---|
| T1/D1 | `01M9C6TQHHZKHC9Y18K4DBMCEH` | 133–160, rationale for checking supplied calibration |
| T2/D1 | `01M9C6X5EFY4QKWS8PAPJN5K29` | 713–723, extracting the scale constant from the known job |
| T2/D2 | `01M9C6ZQA522NYS2A4DS9B553P` | 1259–1267, pre-job experimental plan · 1301–1453, calibration |
| T3/D1 | `01M9C7359MXXJJ2CYYF4A7GC2A` | 2001–2011, scaled track · 2303–2395, capture hypotheses, prediction and confirmation |
| T3/D2 | `01M9C77R2DQA7C3J2HVQXE3MRM` | 2798–2968, exploration and transfer · 3074–3114, competing models and provider stop · 3226, harness outcome |

Two further examples show why the audit matters. The T2/D1 final explanation claimed six lab runs, while the trace records four. The T2/D2 final explanation placed the negative arrival about 0.216 ticks inside the window. Exact replay puts it 0.413 ticks past the leading edge and 0.216 ticks before the trailing edge. Both captures and the victory receipts are verified.
