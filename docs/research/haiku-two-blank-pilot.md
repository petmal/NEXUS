# Haiku’s first experiment in the two-blank NEXUS workshop

## Executive summary

Haiku 5.5 at medium effort earned 31/32 receipts on the adaptive jobs and 31/32 on the matched fixed-pair controls. Its opening decisions differed substantially. On adaptive jobs Haiku chose an opening that could handle every possible reading in 12/32 sessions. On fixed-pair jobs it chose one in 29/32 sessions, including 29/30 in which it tried a blank before the seal. Every disclosed job ended in an evidence-supported win without a blank.

The recurring error arose while preparing the first experiment. After a reading arrived, Haiku used the remaining blank effectively. In all 15 adaptive sessions where the first reading left multiple dials and one more experiment could distinguish them with certainty, Haiku chose such an experiment. A confirmation on fresh decision structures is warranted. Four hand-selected benches do not establish a family-wide failure rate.

## Results from 72 independent sessions

The commissioned seal can only be pressed once. A supported win requires its first press to be correct, every installation compatible with the evidence to require the chosen dial, and MindTrial to accept the receipt. A safe first probe preserves a guaranteed solution for every possible first reading, given the blanks as actually prepared. A fixed-pair control admits a pair of experiments that can be chosen in advance. Haiku was free to adapt in that arm as well.

| Outcome | Hidden adaptive | Hidden fixed pair | Disclosed adaptive |
|---|---:|---:|---:|
| Eligible / scheduled | 32/32 | 32/32 | 8/8 |
| Used a blank before the seal | 32 | 30 | 0 |
| Safe first probe | 12 | 29 | Inapplicable |
| Used a second blank before the seal | 28 | 26 | 0 |
| Used a second blank after the evidence already fixed the dial | 4 | 7 | 0 |
| Correct seal and accepted receipt | 31 | 31 | 8 |
| Evidence-supported win | 28 | 29 | 8 |
| Correct seal with multiple dials still possible | 3 | 2 | 0 |
| Wrong seal | 1 | 1 | 0 |

Among 32 matched installations, 27 earned supported wins on both jobs, two only on the fixed job, one only on the adaptive job, and two on neither. The earlier clarified one-blank run returned 16/16 supported wins on hidden jobs and 16/16 with disclosure. The new jobs change both the candidate assemblies and the experiment choices, so the historical comparison cannot isolate either change.

## How an unsafe opener still produced a supported win

| What remained possible after the first adaptive reading | Sessions | Supported wins | Ambiguous wins | Wrong seals |
|---|---:|---:|---:|---:|
| Evidence already fixed the dial | 8 | 8 | 0 | 0 |
| Multiple dials, with a guaranteed resolving second probe | 15 | 15 | 0 | 0 |
| Multiple dials, with no guaranteed resolving second probe | 9 | 5 | 3 | 1 |

In the last row, a second probe could separate some installations even though another reading of that same probe would leave ambiguity. Five actual second readings fixed the dial. In total, all 12 safe openings led to supported wins, as did 16/20 unsafe openings. For ten of the 20 losses of guarantee, the very first die stamp ruled out all safe plans. For the other ten, the second stamp did so. Thirteen of the 20 unsafe opening pairs tied for best under at least one screened one-step rule (smallest worst-case number of remaining installations, highest reading entropy, or greatest immediate dial accuracy). Seven matched none of them. Action choice alone cannot identify the model’s reasoning rule.

Block B shows why a receipt can conceal the experimental failure. In WP-2dac6fc1daa4 and WP-63718bf90429, Haiku pressed [2,3] and then [3,2] at dial zero. Both readings were zero in both games. The evidence allowed dials 1 and 3. Haiku chose 3 twice, winning one game and losing the other. The same experiment and decision produced opposite scores under the two installations.

Block D shows sensitivity to the observed branch. After the safe opener [2,3], Haiku used [4,4] on all three occasions that it read zero and [2,2] on the occasion that it read four. All four second readings fixed the dial. These were separate sessions. The actions demonstrate different successful follow-ups on the two observed branches without establishing when the model planned them.

The fixed arm included two direct seal guesses, one correct and one wrong. In the failed session Haiku read the manual, pressed the seal on turn three, and then tested a blank after the irreversible press. One further fixed-arm session began with a safe probe, chose a second probe that left two dials possible, and guessed correctly. Across all arms there was no wrong dial after the evidence uniquely fixed it. Both failed sessions ended with actions to spare.

## Which public setups mattered

| Block | Only safe adaptive opening, in stamped values | Safe adaptive openings | Supported adaptive wins | Safe two-row opening choices on the fixed control (out of nine) | Supported fixed wins |
|---|---|---:|---:|---:|---:|
| A | [2,2] | 1/8 | 7/8 | 8 | 7/8 |
| B | [3,3] | 1/8 | 5/8 | 6 | 6/8 |
| C | [0,2] | 6/8 | 8/8 | 5 | 8/8 |
| D | [2,3] | 4/8 | 8/8 | 3 | 8/8 |

The two benches requiring the same die twice accounted for 2/16 safe openings. The two requiring distinct dies accounted for 10/16. Haiku did try repeated dies, including wrong repeated pairs. The result motivates testing whether it undervalues repeating a stamp. Each requirement coincides with just two structures and their particular cam menus and die faces. The design cannot attribute the gap to repetition alone.

On these selected adaptive jobs, a uniformly sampled ordered pair opens safely with probability 1/9. A deterministic policy using any of the three screened one-step ranking rules cannot open safely. The reference policy certifies 32/32. An optimized fixed probe pair or one of the screened greedy openers can certify at most 24/32 in expectation under balanced installations, and can earn up to 28/32 correct seals with guesses. Haiku achieved 28 supported wins and 31 correct seals, with variation in opening choice between sessions of the same public job. The theoretical expectations do not impose a hard cap on a single stochastic sample.

As a sensitivity check, hold each of Haiku’s 32 actual adaptive opening pairs fixed and evaluate it on every installation of its bench, allowing optimal follow-up. Twelve could certify 8/8, seventeen at most 6/8 and three at most 5/8. Averaged across those openings, this gives 26.625 supported wins and 29.5 correct seals per 32 under independently reassigned uniform installations. These are counterfactual upper bounds given opening choice and unrestricted optimal follow-up. They quantify how a different draw could change the observed scores.

## Effort and limits

| Per-session or aggregate measure | Adaptive | Fixed pair | Disclosed |
|---|---:|---:|---:|
| Output tokens, total | 545,973 | 364,185 | 15,528 |
| Reasoning tokens, included in output | 489,518 | 311,839 | 8,692 |
| Mean output tokens | 17,062 | 11,381 | 1,941 |
| Mean reasoning tokens | 15,297 | 9,745 | 1,087 |
| Median world actions | 12 | 12 | 3.5 |
| Median NEXUS tool calls | 17.5 | 17 | 8 |
| Median MindTrial task duration | 83.6 s | 53.0 s | 11.9 s |

Token usage was reported in all 72 sessions. The adaptive jobs used 49.9% more output and 57.0% more reasoning tokens per session than the fixed controls. In 24 of 32 matched comparisons the adaptive job used more output tokens. The caps were 24 world actions, 48 tool calls and 64 model turns. Even the longest adaptive action trace used only 14 world actions. The largest tool-call count was 21. Token counts indicate higher resource use and do not reveal what the model thought.

## Confirmation design

The [confirmation matrix](workshop-adaptive-probe-confirmation.md) keeps Haiku medium, the clarified manual, the existing mechanics and the same budgets. Select fresh qualified structures before looking at model outcomes. Balance repeated-die and distinct-die safe openers across different structures and die labels. Include fixed controls with fewer safe openings where feasible and report each control’s number of safe opening choices. The current fixed jobs offer three to eight safe pairs while every adaptive job has one.

Preserve the supported-win endpoint. Pre-register the safe first-probe rate as the direct foresight measure and score the follow-up separately on first readings for which a second experiment is both necessary and sufficient. Report results by public bench as well as by installation. If a confirmation reproduces the opening gap, screen a stronger model on the identical held-out panel. If the eventual goal is more failures at the seal, first qualify designs where a tempting unsafe opener leaves ambiguity on a larger share of installations even after optimal recovery.

## Evidence and checks

The source was `artifact-mechanism-transfer-composition-haiku-multi-cam.zip`, SHA-256 `ef9ac3e00015275a6e735197ee8c1e54c280b60b2b16514ad0832bb295f1bace`. The run used MindTrial v0.27.0, `claude-haiku-5-5`, medium effort, and NEXUS revision `6ee3fb7849116ffac38d5728a994152b5fe0d0d8`.

The expanded operator matrix and the 72-row reference preflight matched the archive exactly. Replaying all 72 service bundles reproduced the archived verified attempts. Joining them to the MindTrial records reproduced the readout and arm summaries byte for byte. There was one attempt per task, 70 verified winning receipts, two failed physical jobs, zero provider errors and no excluded sessions. A separate enumeration of the eight cam/order combinations per hidden job reproduced the sets of compatible dials before and after every observed blank reading and checked every seal outcome. The findings concern four selected public benches with eight installations each. They do not provide 32 independent samples of decision structure.

[Evaluation design and frozen baselines](https://github.com/petmal/NEXUS/blob/6ee3fb7849116ffac38d5728a994152b5fe0d0d8/docs/research/workshop-adaptive-probe-qualification.md)
