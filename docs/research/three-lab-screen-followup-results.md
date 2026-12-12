# What the work order and the equations each let a player learn

Haiku 5.5, Sonnet 5.5 and GPT-6 Astra each won both follow-up sessions on the two-coil core. All six caught both markers, earned a verified receipt and submitted it successfully. Opus 5.5 had already won the same two tasks. Opening the work order gave all four a reason to measure the orbital state they would need. Supplying the equations gave all four a way to choose calibration experiments before they knew the job.

| What the player knew in the labs | Verified wins on seed 583 | What the players did |
|---|---:|---|
| T1/D1 · Equations, constants and job | 4/4, earlier screen | All fired at ticks (21, 27). Two went directly to the core. |
| T3/D1 · Job visible, equations hidden | 4/4, including historical Opus | All measured the post-capture orbit directly. Haiku used the fifth negative passage. The others used the second. |
| T2/D2 · Equation forms supplied, job sealed | 4/4, including historical Opus | All calibrated the installation in five readings and used the second passage. |
| T3/D2 · Equations hidden, job sealed | 0/4, earlier screen | Two caught only the positive marker. Haiku ran short of actions and Opus stopped before firing. |

Every comparison uses one fresh session per model and condition, the same installation, briefing version 2, an exact calculator and 24 world actions. Models ran at their provider's medium effort. The earlier and current sessions have different recorded revisions and use the same task definitions for each reused condition. These paired observations locate where the four players struggled on this job. Estimating a model's success rate or a tier effect requires fresh installations and replication. [Earlier screen](three-lab-screen-results.md) · [Opus smoke](three-lab-opus-smoke-results.md) · [Follow-up matrix and protocol](three-lab-passage-pilot.md#work-order-and-equation-disclosure-follow-up)

## Astra's orbital calculation

After the positive marker is absorbed, the two packets have charge counts (2, 2). The steady orbital speed at those counts and the increment from the marker's impact are separate quantities. Astra used the impact increment $432/601$ in all three relevant plays. The steady speed explains the difference in its clock calculation.

| Astra session | Orbital evidence and calculation | Steady speed used | Launch ticks and result |
|---|---|---:|---|
| T3/D2 · earlier | Its mixed-count lab test changed counts, diameter and spin together. Its firing worksheet used an effective period of 6 ticks at the job's post-capture setting. | $8/3$ | (21, 52), positive only |
| T3/D1 · new | It set the bench to both counts 2, diameter 2 and spin 1. The meter returned a period of $48/5$. Dividing the circumference of 16 by that period gave the required speed. | $5/3$ | (21, 27), both |
| T2/D2 · new | At diameter 1 and spin 1, periods of 12 at counts (1, 1) and $12/5$ at (2, 2) fixed the orbital constants $K=12$ and $x=1$. After transfer it used the supplied equation at the core's diameter of 2. | $5/3$ | (21, 27), both |

Both winning worksheets used a total post-capture speed of $5/3+432/601=4301/1803$. In T3/D1 Astra obtained the needed steady speed from one direct observation. In T2/D2 it predicted the speed at a diameter it had never tried. The first play leaves its beliefs about the general orbital equation open. The second shows correct calibration and use of the supplied equation. The alternative orbital formula we constructed in the earlier analysis predicts 12 ticks at the T3/D1 setting, so the measured $48/5$ rules it out. [Earlier orbital counterexample](three-lab-screen-results.md#why-a-unique-catalogue-match-can-still-leave-a-scientific-question-open)

## What the other labs contributed

**With the job visible**, all four players installed coils at slots 1 and 3, timed the positive marker at launch speed 3, and timed an opposite-sign follower at launch speed 1 on the primed track. The core has twice the lab's segment length. Doubling the two measured flight times gave $397/108$ and $94504151/11870658$ ticks. Every chosen schedule released the follower after positive capture, preserving the measured order at both coils. This let the players use the track without deriving its general current-retention equation.

The capture bench offered a different test. Its speed control could not be set to the actual impact speed of $432/169$. Haiku measured the increment $3/4$ at speed 3. Before its next reading it chose speed 2 because two candidates predicted different increments there. The reading gave $2/3$, as predicted by $h(v)=v/(1+v)$. Historical Opus also made a successful advance prediction at half speed. Astra measured speeds 1, 2 and 3 and used the saturating equation in its worksheet. Those are distinct levels of evidence for a player's proposed relationship.

**With the job sealed and the equations supplied**, all four took two ring readings, two orbit readings and one capture reading. A fresh-coil shot fixed the speed multiplier and its positive complementary coefficient. A follower tested retained current. Haiku used a same-sign follower at slot 1, Sonnet used a same-sign follower at slot 4, and Astra and Opus used an opposite-sign follower at slot 1. Together with the orbit and capture measurements, their results fixed the six constants at $c=12/13$, $s=5/13$, $b=1/8$, $K=12$, $x=1$ and $k=1$ in the player-facing equations. Before the work order opened, 111 jobs were still possible under the one compatible installation law. Once the actual job opened, four schedules guaranteed a win under the remaining evidence.

## Could another capture equation win?

Yes. Join the actual speed increments at the four legal capture-bench speeds $1/2,1,2,3$ with straight lines. This candidate agrees with every available capture reading. Between speeds 2 and 3 its increment is $2/3+(v-2)/12$. At the core impact speed $432/169$ it gives $241/338$, while the installed curve gives $432/601$. Holding the measured orbit and track physics fixed, exact enumeration over all legal clocks produces the **same four winning pairs and passages** under both curves. Pair (21, 27) wins on passage 2, (22, 41) on passage 4, and both (21, 47) and (22, 48) on passage 5. This is an analyst's test of what the task can distinguish.

The pair (21, 27) works for **every** increment between the two observed values $2/3$ and $3/4$. Both endpoints put the negative marker inside the same second passage, and its phase there varies linearly with the increment. A player assuming only that the response is monotone between speeds 2 and 3 could therefore certify this pair without choosing a curve. Haiku deliberately selected (21, 47) for its larger margin under the fitted law. It really does land farther from the nearest inlet edge, 0.291 ticks versus 0.216 for (21, 27). The fifth passage accumulates more phase error when the assumed increment changes, so its margin answers a different question from robustness to uncertainty about the law.

## Actions, calculator use and tokens

| Model | T3/D1 readings / actions / calculator calls | T3/D1 output / reasoning tokens | T2/D2 readings / actions / calculator calls | T2/D2 output / reasoning tokens |
|---|---:|---:|---:|---:|
| Haiku 5.5 | 8 / 20 / 5 | 48,420 / 44,983 | 5 / 14 / 9 | 19,190 / 15,185 |
| Sonnet 5.5 | 8 / 20 / 5 | 9,483 / 6,649 | 5 / 14 / 4 | 5,804 / 3,369 |
| GPT-6 Astra | 7 / 18 / 2 | 1,557 / 362 | 5 / 14 / 3 | 1,472 / 251 |
| Opus 5.5, historical | 7 / 18 / 6 | 9,963 / 6,219 | 5 / 14 / 5 | 5,785 / 2,190 |

Output includes reasoning in every row. Haiku and Sonnet used the same number of world actions in each condition. Haiku used 6.8 times Sonnet's reported reasoning tokens on the visible job and 4.5 times on the sealed calibration. Six of Haiku's 14 calculator calls returned worksheet errors. It also caught a missing launch-time offset before firing. Sonnet recovered from one worksheet error in nine calls. Astra had none in five. These were calculator responses inside successful sessions. Across providers, token accounting and effort settings differ. The earlier sealed, hidden-law failure used 6,887 reasoning tokens for Astra, versus 362 and 251 for its two wins here.

## Next comparison

Run Astra first on up to three fresh installations, each with a T3/D1 and a T3/D2 session. Keep the equations hidden in both, with the same calculator and budget. Score the chosen orbital settings, the pre-increment speed used at firing where observable, each capture, and the accepted receipt. This tests whether the value of seeing the work order recurs on other installations before spending credits on another full model screen.

Before using a job to test generalization, enumerate whether direct target measurements and interpolation admit a common winning schedule. For a test of competing laws, include a legal experiment that separates them and choose a core where the distinction changes the required action. The straight-line rival above agrees at every current bench speed. An additional legal speed such as $5/2$ would distinguish these particular curves and still leave $432/169$ unmeasured. A prediction recorded before revealing the new reading would give an additional observable test of discovery.

## Verification

The six original NEXUS action audits were replayed, all six receipts checked with their original verifier secrets, and the per-model readouts and combined comparison reproduced. Every new session finished with one compatible catalogue law and four common winning schedules for the revealed job. Players in T3 did not have the catalogue. The two Opus cells reuse the previous verified record. MindTrial was v0.27.0. The new sessions ran NEXUS revision e7983b8111e9c33fc9cd8cf9e6547bdef1780bae. The supplied archive core-three-lab-screen-2.zip has SHA-256 f0ad68edfcb3542b4a6f227f915b4a21c08856290854c9c743ba2c6abb0745b4. [Recorded comparison and provenance](three-lab-screen-followup-results.json)

| Model | Evidence in its MindTrial log in the supplied archive |
|---|---|
| Astra | Lines 267–283 and 443–460 cover the visible-job track and firing worksheets. Lines 879–890 and 1124–1162 cover the sealed calibration and recomputed speed. |
| Haiku | Lines 691–733 cover the advance capture prediction. Lines 763–867 cover the clock search and passage choice. Lines 1701–1892 cover the sealed-job worksheets and offset correction. |
| Sonnet | Lines 192–362 and 448–563 cover the visible-job track, capture and orbital calculations. Lines 939–1152 and 1247–1318 cover calibration and the final clock. |
| Opus | [Original smoke trace references](three-lab-opus-smoke-results.md#trace-references) |
