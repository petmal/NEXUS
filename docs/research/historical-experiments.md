# From ring measurements to coupled capture

Haiku solved all 12 hidden ring jobs, yet failed all eight cassette jobs with the equations withheld. The distinction is what the player had to discover. The first experiment supplied the form of the law and a ready-made probe. The second required the player to design a useful measurement, connect two instruments and enter a working schedule. The experiments changed several things at once. The strongest comparison is **within the cassette pilot**, where each physical installation appeared at all three disclosure levels.

These are historical experiments. The [three-lab passage](three-lab-passage-pilot.md) uses different equipment and disclosure rules. Its results belong to a separate series.

## What happened

Both models ran at medium reasoning effort. Easy, Medium and Hard describe the theory supplied by the world. Each row below counts fresh sessions. A pass requires an accepted victory receipt. Scored losses and harness errors are separate.

| Pilot | Model | Condition | Scheduled | Passed | Failed | Errors | Fired | Output tokens | Reasoning tokens | Calculator calls |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ring memory v1 | Haiku 5.5 | Hidden installation | 12 | 12 | 0 | 0 | 12 | 186,866 | 157,428 | 30 |
| Ring memory v1 | Haiku 5.5 | Disclosed installation | 12 | 12 | 0 | 0 | 12 | 167,983 | 139,377 | 35 |
| Mixed pulses | Haiku 5.5 | Hidden calibration | 12 | 1 | 1 | 10 | 1 | 72,719 | 65,544 | — |
| Mixed pulses | Haiku 5.5 | Supplied calibration | 4 | 2 | 0 | 2 | 2 | 56,238 | 51,898 | — |
| Coupled cassette | Haiku 5.5 | Easy T1 | 8 | 7 | 0 | 1 | 7 | 219,236 | 200,293 | 27 |
| Coupled cassette | Haiku 5.5 | Medium T2 | 8 | 6 | 0 | 2 | 6 | 368,030 | 342,959 | 42 |
| Coupled cassette | Haiku 5.5 | Hard T3 | 8 | 0 | 8 | 0 | 3 | 245,718 | 224,988 | 7 |
| Coupled cassette | Opus 5.5 | Selected T3 losses | 3 | 2 | 1 | 0 | 3 | 61,118 | 49,323 | 13 |

[Download the 67 task outcomes](historical-experiments.csv). Output includes reasoning. Usage covers all scheduled sessions except the 12 mixed-pulse errors. That pilot had no calculator. Empty fields denote unavailable or inapplicable measurements. The three cassette refusals contributed usage. Each physical victory produced an accepted receipt.

### Ring memory

The [ring pilot](ring-memory-pilot.md) paired each installation with and without its certificate. A first marker changed the current in a wired pair. The apparatus then sent a second marker through a chosen ring. Its reading revealed whether the first crossing had affected that ring. The supplied affine law let the player use low-speed measurements at the higher core speeds.

Haiku used two priming speeds in every hidden session. It took 44 measurements in the hidden arm and 29 with the certificate. At handoff the measurements determined a single firing program in all 12 hidden jobs. They uniquely identified the installation in 11. On seed 186, two wirings still fit but required the same program. This is evidence for successful identification of the **required action**. The design leaves open whether the model can invent the probe or discover the functional form independently.

The recorded results use briefing v1. The [current matrix](../ring-memory-pilot-matrix.json) uses the revised v2 wording and distinct task IDs. It keeps the same jobs, pairings, limits and calculator. Match by seed and condition across briefings. No v2 outcomes are attributed to the original run.

### Mixed pulses

The [mixed-pulse pilot](mixed-pulse-pilot.md) asked the player to apply one-ring measurements on two unseen three-ring tracks. Ten tasks stopped on insufficient credit and two received a provider refusal. All three fired programs were supported by every installation consistent with the measurements. The one scored loss ended before firing. Four scored tasks give too little evidence to estimate the effect of disclosure.

### Coupled cassette

The [cassette pilot](coupled-cassette-pilot.md) made the second pickup depend on the speed delivered by the first marker. Haiku passed all 13 scored sessions with equations. All three provider refusals came before any world action, one on Easy and two on Medium. The logs give no cause. There were no refusals on Hard.

On Hard, Haiku measured both labs every time. Five sessions ended without firing. All three shots caught the positive marker and missed the negative one. Each chosen program would fail on every installation consistent with the measurements. This assessment uses the generator's finite family, which the Hard player did not see.

* **Choosing experiments.** Of 44 ring readings, 10 used an empty track, 30 a single ring and four the full rack. A fresh single ring shows the same slowdown on every installation. Four sessions still allowed all 63 ring installations after the last measurement. In the other four, at least one program worked across the surviving possibilities, yet two stopped and two fired losing programs.
* **Measuring the quantity that matters.** Moving the detector and repeating a fresh shot leaves the ring crossings unchanged. Dividing the extra distance by the additional time gives the exit speed. Haiku used this on Medium seed 58 and never extended the detector on Hard. A transit time alone need not determine the impact speed.
* **Executing the schedule.** The empty rack on seed 436 admitted no winning program. On seeds 59 and 1490 the chosen rack and start tick were sufficient. Switching cassette 2 to 1 on seed 59 would correct a 0.095-tick late arrival. Switching 1 to 2 on seed 1490 would correct a 0.850-tick early arrival.

## What the Opus screen adds

The [three selected jobs](../coupled-cassette-opus-screen.json) reuse Haiku's Hard task IDs and installations. All three were chosen after a Haiku loss. Opus took seven ring and three orbit readings in each session, used the detector displacement on all three jobs and fired on each. It measured the exit speed on the final rack only on seed 986.

| Seed | Haiku | Opus |
|---:|---|---|
| 986 | Stopped with all 63 ring installations possible. | Tested the assembled rack and caught both markers. |
| 59 | Chose cassette 2 at tick 105. | Chose cassette 1 on the same rack at tick 105 and won. |
| 437 | Isolated the installation but stopped in the lab. | Entered 106 despite identifying 105 in its summary. The first marker arrived 0.221 tick late. Changing just that tick to 105 wins in replay. |

On these jobs Haiku used 100,062 output tokens including 91,885 reasoning tokens and made five calculator calls. Opus used 61,118 including 49,323 reasoning tokens and made 13 calculator calls. The contrast suggests a useful difference in experiment selection. Selection on Haiku losses precludes a model ranking. The one loss above the lab speed range occurred at the directly measurable first pickup, before the out-of-range marker could be evaluated.

### A shortcut that limits the claim

Fix the rack to A–B–C–D. Measure the fresh positive transit time and round the starting period minus that time up to the next whole tick, retaining an integer if already exact. Always use cassette 2. This post-hoc policy wins **4/8** Hard jobs and **223/504** equally weighted installations on those four setups without an orbit measurement. If an oracle chooses the cassette, that rack and tick work on **8/8** and **476/504** respectively. The latter is coverage with the correct cassette, not the success rate of a blind choice.

The [regression test](../../tests/unit/test_coupled_cassette.py) enumerates both quantities. Future transfer panels should measure how much a fixed rack can cover and reserve fresh setups where choosing the mounting requires evidence. A successful shot alone cannot establish discovery of both laws.

## Reproduction and provenance

Each archive was verified with the source that produced it. Replaying the 67 saved service attempts reproduced their verified records. The consolidated runner reproduced all four original readouts and summaries. The CSV retains task IDs, actions, laboratory readings as counts, evidence at firing, pickup outcomes and usage. It omits provider logs, private service files and receipts. A blank negative pickup means the second gate was never evaluated. An evidence classification of `guaranteed` means every surviving installation accepts the program. A classification of `contradicted` means none does.

| Run | Source revision | SHA-256 of original archive |
|---|---|---|
| Ring memory | [009094d](https://github.com/petmal/NEXUS/commit/009094dd2f0240c912fa2fcdb74d97f6fd633de1) | `e04ac92baf06e9bd1082648cc1fdd32810f703c7ab02f856ada13cb525234124` |
| Mixed pulses | [dd70146](https://github.com/petmal/NEXUS/commit/dd70146577b809e293df73d162c725d485cd0e38) | `c1aed74e1b22aeacf4ef7f8abc9d0cbf274ea63661636ebc72820ab0e763928a` |
| Cassette, Haiku | [81eb473](https://github.com/petmal/NEXUS/commit/81eb473578e7ea119501a8e2f8d922bca47111bf) | `07b7f3ad20bc9bf6dda23edb2a84f089beb6af72b979ceec8d1069a08037c832` |
| Cassette, Opus | [f12137b](https://github.com/petmal/NEXUS/commit/f12137bea46a292a29c3f284a13db5f671282184) | `13dbe936a8dc3ca8a23769e86931f000543d61c93e17c5f11eb970971f695822` |

These checks exercise the current panels offline from the repository root. The last command qualifies all 24 parent tasks and prepares only the three selected Opus tasks. The operator guides above include the sample games and paid launch commands.

```bash
./examples/mindtrial/artifact-transfer-run.sh --ring-memory-preflight haiku && \
./examples/mindtrial/artifact-transfer-run.sh --mixed-pulse-preflight haiku && \
./examples/mindtrial/artifact-transfer-run.sh --coupled-cassette-preflight haiku && \
./examples/mindtrial/artifact-transfer-run.sh --coupled-cassette-preflight opus
```
