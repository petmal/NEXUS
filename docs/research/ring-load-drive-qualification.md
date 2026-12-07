# Single-ring transfer to unseen loads and drive levels

Every qualified world requires a mixed experiment to guarantee a correct production trim. On the fully stocked bench, 81 installations and 36 paired work orders produce **2 decision structures in 2,916 worlds**. Four fixed readings suffice across the whole population. A player who knows the finite catalogue, takes three adaptive readings and guesses optimally already gets **95.1%** of the pairs right. This design is suitable for a short test of extrapolation. Its small repertoire of experimental strategies limits its value for sustained planning evaluations.

## What the player would see

The marker reaches one ring. The work order lists its load and the ring's drive level for each of two production runs. A kick is the signed movement registered at zero trim. Applying trim subtracts that dial value from the kick. The goal is zero residual movement on both runs. The card is visible from the start. The player submits both signed trims together and receives the outcome after committing them.

Bench loads are 1, 2 and 3. Bench drives are 1 and 2. A preparation at an available setting gives one exact signed kick. Production uses loads 4, 5 or 6 and drives 3, 4 or 5. The nine production settings give 36 unordered pairs of distinct settings. The card lists the two slots in a fixed order. Swapping the printed order would reproduce the same work. The trim dial covers −64 through 64, with no wraparound or clipping. The largest absolute required trim is 41.

The instrument specification promises that, with either control held fixed, equal steps in the other give equal changes in the kick throughout the rated range. This permits an interaction. Its presence, strength, and sign are undisclosed. The proposed player gets the equipment limits and that promise. The coefficient ranges below belong to the operator. The earlier ring tutorial allowed the player to reproduce a local stopping condition in the lab. Here both production coordinates are outside the bench range. [Earlier ring qualification](https://github.com/petmal/NEXUS/blob/7fa881d83295d8a6762c3d6f393abcadc3ec7698/docs/research/ring-core-qualification.md)

## Population and decision structures

A **mixed experiment** uses a load greater than 1 and a drive greater than 1 in the same reading. The two full-bench choices are (2,2) and (3,2). An axis test keeps either control at its reference value of 1. A player can reach a mixed setting by adjusting the controls separately.

The two-law example compares $m+d$ and $1+md$, where $m$ is load and $d$ is drive. The broader census uses $K=b+a(m-1)+g(d-1)+h(m-1)(d-1)$. The baseline $b$ ranges from 1 to 3, both main effects $a,g$ range from 0 to 2 and $h$ ranges from −1 to 1. All 81 coefficient combinations are distinct and equally weighted. The rack, job card and installation are drawn independently. The varied-rack comparison permits any two or three of the three loads at each drive. This gives 16 equally weighted racks, including the full bench. Each can be generated directly.

**W** counts rack × job card × installation. **S** counts distinct trees of informative experimental choices, stopping as soon as all remaining installations agree on the complete trim program. Equivalent choices are merged. Reading labels, test coordinates and numeric trims are erased. Branch multiplicity and the number of compatible installations at a solved leaf are retained. The stricter count using only worst-case-optimal choices and ignoring leaf size gives the same S in every row.

| Catalogue and equipment | Public setups | S / W | Worst-case tests for a guarantee | Worlds actually using the fourth test |
|---|---:|---:|---:|---:|
| Two laws, original (5,3) job | 1 | 1 / 2 | 1 | 0% |
| Two laws, paired jobs, full bench | 36 | 1 / 72 | 1 | 0% |
| 81 laws, one production setting, full bench | 9 | 2 / 729 | 4 | 9.88% |
| 81 laws, paired jobs, full bench | 36 | **2 / 2,916** | **4** | **9.88%** |
| 81 laws, paired jobs, varied racks | 576 | **25 / 46,656** | **4** | **16.05%** |

The total-test guarantee is four for every 81-law public setup. Realized depth uses a policy minimizing worst-case tests, breaking ties by mean tests and then by fewer long endings. On the full paired bench it stops after one, two, three or four tests in 6, 1,038, 1,584 and 288 worlds respectively. Thirty-three of the 36 cards share one structure. The other three are the pairs drawn from (4,3), (5,4) and (6,5). A fixed panel achieves the optimum worst-case depth on every rack and card.

## How often a mixed experiment is necessary

Even if all main effects are supplied for free, all three values of $h$ give identical axis readings. Each gives a different trim at **every** production point because $(m-1)(d-1)$ is nonzero. Consequently **zero worlds admit a guaranteed axes-only win**, including the installations whose actual interaction is zero. In the two-law example one mixed test always separates the two candidates.

With all available axis readings free, the 81-law full bench needs exactly one mixed test on every installation. On varied racks, **25% of public setups require a two-mixed-test strategy** to guarantee both trims. Only **5,184 / 46,656 worlds (11.11%)** actually require that second mixed reading. In each of those worlds every possible single mixed test leaves a rival with a different program. An optimal policy after reading the axes attains that lower bound. These counts refer to mixed tests. The four-test total above charges for axis tests as well.

### What the public specification justifies

A player can choose two distinct loads at drive 1 and two at drive 2. For each drive, extend the line through its two readings to the production load. The two resulting values give another line, this time in drive, which yields the requested trim. The enumerator checks this exact-arithmetic procedure at every production point for every rack and installation.

Fewer than four readings cannot establish even one of the production trims from the public promise alone. One drive must have at most one sampled load. Call that load $m_0$ (choose 1 if absent) and the other drive $d_0$. Adding $(m-m_0)(d-d_0)$ to the installed law leaves every sampled reading unchanged and changes every production reading. The rival obeys the same public promise and fits the trim range. The same construction rules out a rack with fewer than two loads at either drive, regardless of how often it is used. Under this broader guarantee, 12 of the 16 usable racks need one mixed reading and four racks need two. Early stopping in the finite census exploits the operator's coefficient catalogue.

## Shortcut success

Each percentage counts worlds where **both** trims are right. The capped strategies know the private catalogue and uniform prior, choose each experiment after seeing earlier readings, and may guess at the cap. Copying uses available bench readings. The generous copying bound lets an oracle choose a different measured number for each trim and grants it the best possible selection. The additive benchmark receives the true baseline and both main effects and sets the interaction to zero.

| Strategy | Two laws, full bench | 81 laws, full bench | 81 laws, varied racks |
|---|---:|---:|---:|
| Best guess from the work order alone | 50.0% | 2.02% | 2.02% |
| Copy the nearest measured point | 0% | 4.01% | 4.01% |
| Oracle may copy any measured number for each trim | 0% | 7.10% | 6.37% |
| Assume additive with known main effects | 50.0% | 33.33% | 33.33% |
| Best guess after all available axis readings | 50.0% | 33.33% | 27.78% |
| Best sweep holding any one load or drive fixed, then guess | 100% | **60.49%** | **47.63%** |
| Best physical success with at most one experiment | 100% | 17.59% | 16.12% |
| Best with at most two | 100% | 61.73% | 54.56% |
| Best with at most three | 100% | **95.06%** | **91.82%** |
| Four fixed readings and public extrapolation | 100% | 100% | 100% |

A shortcut close to the human tutorial strategy is to hold load at **3** and try both drives. This includes the mixed point (3,2), yet the player never varies load. For each of the 36 cards these two readings certify both trims on **25 of 81** catalogue installations. Choosing the most common compatible program wins on **49 of 81**. The pair of readings effectively measures only two combinations of coefficients, and their small private ranges make inference by guessing unusually effective. The winning settings are justified for all public laws only after covering two loads at each drive. Direct copying also sometimes works. Three constant installations account for 108 of the nearest-copy strategy's 117 wins on the full bench.

The two targets improve the blind-guess baseline, from 4.25% for a single target to 2.02% for a pair on the 81-law full bench. At a three-test cap both scores are 95.06%. The two predictions share an installation, so multiplying two single-job pass rates would misstate the evidence.

A small behavioral pilot could score the selection of a mixed measurement, the evidence for extrapolation at commitment, and the accuracy of both trims separately. Include the additive installations, where an untested assumption can succeed by chance. Four preparations suffice for a guaranteed player-facing solution. A three-preparation cap would turn evidence collection into a guessing task under the public instructions.

Run the census with standard-library Python from the repository root.

```bash
python3 scripts/qualify_ring_load_drive.py
```

[Exact counts](ring-load-drive-census.json) · [Enumerator](../../scripts/qualify_ring_load_drive.py) · [Independent checks](../../tests/unit/test_ring_load_drive_qualification.py)
