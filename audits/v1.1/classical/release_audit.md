<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-CLASSICAL-AUDIT-REPORT-V020-0001 -->

# MORP Release Audit

- Status: **PASSED**
- Generated: `2026-12-10T20:53:49.117682+00:00`
- Python: `3.13.5`
- Platform: `Linux-6.18.64-x86_64-with-glibc2.41`

## Protocol

- Dimension: 5
- NFE per optimizer/benchmark case: 64
- Seed: 2026
- Population size: 8
- Plugins included: no

## Summary

| Measure | Count |
|---|---:|
| Benchmark Count | 17 |
| Algorithm Count | 16 |
| Optimum Checks | 17 |
| Optimizer Matrix Checks | 272 |
| Determinism Checks | 48 |
| Total Checks | 337 |
| Passed Checks | 337 |
| Failed Checks | 0 |

## Benchmark optimum checks

| Benchmark | Status | Declared optimum | Evaluated optimum |
|---|---|---:|---:|
| Sphere | passed | 0.0 | 0.0 |
| Rosenbrock | passed | 0.0 | 0.0 |
| Rastrigin | passed | 0.0 | 0.0 |
| Ackley | passed | 0.0 | 4.440892098500626e-16 |
| Griewank | passed | 0.0 | 0.0 |
| Schwefel | passed | 0.0 | 0.0 |
| Zakharov | passed | 0.0 | 0.0 |
| Levy | passed | 0.0 | 1.4997597826618576e-32 |
| Dixon-Price | passed | 0.0 | 1.9721522630525295e-31 |
| Styblinski-Tang | passed | -195.8308285188571 | -195.8308285188571 |
| Sum Squares | passed | 0.0 | 0.0 |
| Bent Cigar | passed | 0.0 | 0.0 |
| Discus | passed | 0.0 | 0.0 |
| Salomon | passed | 0.0 | 0.0 |
| Alpine 1 | passed | 0.0 | 0.0 |
| HappyCat | passed | 0.0 | 0.0 |
| Elliptic | passed | 0.0 | 0.0 |

## Optimizer contract matrix

| Algorithm | Benchmark | Status | NFE | Best fitness |
|---|---|---|---:|---:|
| RandomSearch | Sphere | passed | 64 | 1258.384416548408 |
| RandomSearch | Rosenbrock | passed | 64 | 278427.1019212063 |
| RandomSearch | Rastrigin | passed | 64 | 36.88664198195356 |
| RandomSearch | Ackley | passed | 64 | 14.38901101300013 |
| RandomSearch | Griewank | passed | 64 | 12.328266661065577 |
| RandomSearch | Schwefel | passed | 64 | 1070.7158094900467 |
| RandomSearch | Zakharov | passed | 64 | 59.451798500305856 |
| RandomSearch | Levy | passed | 64 | 5.56109945403292 |
| RandomSearch | Dixon-Price | passed | 64 | 418.33262093324134 |
| RandomSearch | Styblinski-Tang | passed | 64 | -137.8520247346283 |
| RandomSearch | Sum Squares | passed | 64 | 28.47208010842739 |
| RandomSearch | Bent Cigar | passed | 64 | 945787383.385852 |
| RandomSearch | Discus | passed | 64 | 84203.9061136876 |
| RandomSearch | Salomon | passed | 64 | 4.585402044589104 |
| RandomSearch | Alpine 1 | passed | 64 | 3.294550444553918 |
| RandomSearch | HappyCat | passed | 64 | 1.304368628236678 |
| RandomSearch | Elliptic | passed | 64 | 17740257.51239229 |
| PSO | Sphere | passed | 64 | 1452.3351036181825 |
| PSO | Rosenbrock | passed | 64 | 1281783.5080433963 |
| PSO | Rastrigin | passed | 64 | 46.13964352701487 |
| PSO | Ackley | passed | 64 | 11.575848798870753 |
| PSO | Griewank | passed | 64 | 14.03426004605903 |
| PSO | Schwefel | passed | 64 | 1063.1676188504 |
| PSO | Zakharov | passed | 64 | 58.850284198374005 |
| PSO | Levy | passed | 64 | 8.673212094383645 |
| PSO | Dixon-Price | passed | 64 | 130.0461826866872 |
| PSO | Styblinski-Tang | passed | 64 | -143.20573068286419 |
| PSO | Sum Squares | passed | 64 | 11.634158019528353 |
| PSO | Bent Cigar | passed | 64 | 566841592.2893682 |
| PSO | Discus | passed | 64 | 56270.178311657975 |
| PSO | Salomon | passed | 64 | 4.388384547267713 |
| PSO | Alpine 1 | passed | 64 | 3.294550444553918 |
| PSO | HappyCat | passed | 64 | 1.0559604714063644 |
| PSO | Elliptic | passed | 64 | 1987089.961590918 |
| DE | Sphere | passed | 64 | 1448.434312179647 |
| DE | Rosenbrock | passed | 64 | 306125.21942885057 |
| DE | Rastrigin | passed | 64 | 40.69871977504563 |
| DE | Ackley | passed | 64 | 16.930127625706245 |
| DE | Griewank | passed | 64 | 13.281419223578279 |
| DE | Schwefel | passed | 64 | 1120.783216756801 |
| DE | Zakharov | passed | 64 | 15.191182769995704 |
| DE | Levy | passed | 64 | 2.372655058804603 |
| DE | Dixon-Price | passed | 64 | 987.5718606132561 |
| DE | Styblinski-Tang | passed | 64 | -123.4928865254522 |
| DE | Sum Squares | passed | 64 | 77.25610971120358 |
| DE | Bent Cigar | passed | 64 | 868676532.0823263 |
| DE | Discus | passed | 64 | 91483.00482749345 |
| DE | Salomon | passed | 64 | 5.411332853451529 |
| DE | Alpine 1 | passed | 64 | 3.294550444553918 |
| DE | HappyCat | passed | 64 | 1.0591425933810874 |
| DE | Elliptic | passed | 64 | 3648284.8690487007 |
| GWO | Sphere | passed | 64 | 332.89525539220574 |
| GWO | Rosenbrock | passed | 64 | 19273.100804690202 |
| GWO | Rastrigin | passed | 64 | 27.68293515928284 |
| GWO | Ackley | passed | 64 | 8.964443631422665 |
| GWO | Griewank | passed | 64 | 3.9594676858163353 |
| GWO | Schwefel | passed | 64 | 1495.377892126674 |
| GWO | Zakharov | passed | 64 | 14.553036190693742 |
| GWO | Levy | passed | 64 | 1.4915557694391879 |
| GWO | Dixon-Price | passed | 64 | 31.111672173816242 |
| GWO | Styblinski-Tang | passed | 64 | -163.69446097002847 |
| GWO | Sum Squares | passed | 64 | 15.865460205507356 |
| GWO | Bent Cigar | passed | 64 | 222481555.30047596 |
| GWO | Discus | passed | 64 | 647487.43428049 |
| GWO | Salomon | passed | 64 | 2.6030513458006173 |
| GWO | Alpine 1 | passed | 64 | 2.7246500547287438 |
| GWO | HappyCat | passed | 64 | 0.33704759191552924 |
| GWO | Elliptic | passed | 64 | 261849.96830370725 |
| WOA | Sphere | passed | 64 | 886.5054098931784 |
| WOA | Rosenbrock | passed | 64 | 778.4823515053979 |
| WOA | Rastrigin | passed | 64 | 41.638346307859834 |
| WOA | Ackley | passed | 64 | 4.935339125313707 |
| WOA | Griewank | passed | 64 | 8.856229905769702 |
| WOA | Schwefel | passed | 64 | 1016.7235521689595 |
| WOA | Zakharov | passed | 64 | 11.938161224106633 |
| WOA | Levy | passed | 64 | 8.512539004965191 |
| WOA | Dixon-Price | passed | 64 | 11.740811831421533 |
| WOA | Styblinski-Tang | passed | 64 | -150.1239849491829 |
| WOA | Sum Squares | passed | 64 | 11.011840683492082 |
| WOA | Bent Cigar | passed | 64 | 177222874.72941253 |
| WOA | Discus | passed | 64 | 10318.930542872924 |
| WOA | Salomon | passed | 64 | 0.5664334326772182 |
| WOA | Alpine 1 | passed | 64 | 2.291251446433284 |
| WOA | HappyCat | passed | 64 | 0.4419372000251107 |
| WOA | Elliptic | passed | 64 | 216448.0374535536 |
| ABC | Sphere | passed | 64 | 1716.4701492380095 |
| ABC | Rosenbrock | passed | 64 | 848524.4092032008 |
| ABC | Rastrigin | passed | 64 | 13.080976105082492 |
| ABC | Ackley | passed | 64 | 16.8174463522573 |
| ABC | Griewank | passed | 64 | 11.652693272529142 |
| ABC | Schwefel | passed | 64 | 950.9739857992467 |
| ABC | Zakharov | passed | 64 | 9.131487084508237 |
| ABC | Levy | passed | 64 | 3.3576924194559075 |
| ABC | Dixon-Price | passed | 64 | 226.4580353632395 |
| ABC | Styblinski-Tang | passed | 64 | -153.06293705785103 |
| ABC | Sum Squares | passed | 64 | 37.77274431142572 |
| ABC | Bent Cigar | passed | 64 | 456596842.27083504 |
| ABC | Discus | passed | 64 | 8801690.656650113 |
| ABC | Salomon | passed | 64 | 6.579334272490049 |
| ABC | Alpine 1 | passed | 64 | 1.4627985362607328 |
| ABC | HappyCat | passed | 64 | 1.074375931726581 |
| ABC | Elliptic | passed | 64 | 10941170.57309851 |
| GA | Sphere | passed | 64 | 1176.0173336665302 |
| GA | Rosenbrock | passed | 64 | 488954.5550895493 |
| GA | Rastrigin | passed | 64 | 14.560866790425763 |
| GA | Ackley | passed | 64 | 11.468193420038306 |
| GA | Griewank | passed | 64 | 11.29708192755763 |
| GA | Schwefel | passed | 64 | 1122.7137687066624 |
| GA | Zakharov | passed | 64 | 30.324196275949227 |
| GA | Levy | passed | 64 | 4.633809006452746 |
| GA | Dixon-Price | passed | 64 | 1911.3643158092493 |
| GA | Styblinski-Tang | passed | 64 | -136.3459277882776 |
| GA | Sum Squares | passed | 64 | 13.53195278134779 |
| GA | Bent Cigar | passed | 64 | 1444952799.071373 |
| GA | Discus | passed | 64 | 488940.08053659275 |
| GA | Salomon | passed | 64 | 3.4522284116346293 |
| GA | Alpine 1 | passed | 64 | 2.0646428997067336 |
| GA | HappyCat | passed | 64 | 0.7592513096264093 |
| GA | Elliptic | passed | 64 | 27781115.3307223 |
| SA | Sphere | passed | 64 | 413.842311767884 |
| SA | Rosenbrock | passed | 64 | 27998.576517875485 |
| SA | Rastrigin | passed | 64 | 37.020700867006326 |
| SA | Ackley | passed | 64 | 10.098056360505016 |
| SA | Griewank | passed | 64 | 4.72494422777287 |
| SA | Schwefel | passed | 64 | 1221.6525024391294 |
| SA | Zakharov | passed | 64 | 33.53761449665058 |
| SA | Levy | passed | 64 | 5.575049933399385 |
| SA | Dixon-Price | passed | 64 | 144.0577362196804 |
| SA | Styblinski-Tang | passed | 64 | -176.96411271746987 |
| SA | Sum Squares | passed | 64 | 13.742443491852367 |
| SA | Bent Cigar | passed | 64 | 139774148.26988742 |
| SA | Discus | passed | 64 | 1518255.1629393871 |
| SA | Salomon | passed | 64 | 3.31386855360343 |
| SA | Alpine 1 | passed | 64 | 3.294550444553918 |
| SA | HappyCat | passed | 64 | 0.6927229824702696 |
| SA | Elliptic | passed | 64 | 6201082.207306253 |
| FA | Sphere | passed | 64 | 197.51108589818335 |
| FA | Rosenbrock | passed | 64 | 25567.55240347448 |
| FA | Rastrigin | passed | 64 | 16.85409896082131 |
| FA | Ackley | passed | 64 | 10.993437987425574 |
| FA | Griewank | passed | 64 | 2.421284184044933 |
| FA | Schwefel | passed | 64 | 1391.4959771810293 |
| FA | Zakharov | passed | 64 | 15.134084671045098 |
| FA | Levy | passed | 64 | 3.1271517115135756 |
| FA | Dixon-Price | passed | 64 | 9.510365218082505 |
| FA | Styblinski-Tang | passed | 64 | -174.1157257663586 |
| FA | Sum Squares | passed | 64 | 1.9251239615842846 |
| FA | Bent Cigar | passed | 64 | 163888118.81813306 |
| FA | Discus | passed | 64 | 53060.894111077905 |
| FA | Salomon | passed | 64 | 2.9325968997778378 |
| FA | Alpine 1 | passed | 64 | 1.7183421608821812 |
| FA | HappyCat | passed | 64 | 0.686259325113332 |
| FA | Elliptic | passed | 64 | 5050504.417235744 |
| BA | Sphere | passed | 64 | 2632.276169954362 |
| BA | Rosenbrock | passed | 64 | 359240.8287013505 |
| BA | Rastrigin | passed | 64 | 17.288393400829634 |
| BA | Ackley | passed | 64 | 18.765852926641536 |
| BA | Griewank | passed | 64 | 24.91327428586519 |
| BA | Schwefel | passed | 64 | 975.1977238101624 |
| BA | Zakharov | passed | 64 | 28.393016022251064 |
| BA | Levy | passed | 64 | 5.8609622642637 |
| BA | Dixon-Price | passed | 64 | 342.8848450398185 |
| BA | Styblinski-Tang | passed | 64 | -166.95556745724815 |
| BA | Sum Squares | passed | 64 | 47.6497765472166 |
| BA | Bent Cigar | passed | 64 | 429802878.77718014 |
| BA | Discus | passed | 64 | 19502.528275567107 |
| BA | Salomon | passed | 64 | 7.400455761342369 |
| BA | Alpine 1 | passed | 64 | 1.0332885546390433 |
| BA | HappyCat | passed | 64 | 0.6650839064554241 |
| BA | Elliptic | passed | 64 | 40499322.52861372 |
| SCA | Sphere | passed | 64 | 308.59247015058753 |
| SCA | Rosenbrock | passed | 64 | 30539.18885614685 |
| SCA | Rastrigin | passed | 64 | 36.767415296774075 |
| SCA | Ackley | passed | 64 | 9.886629973407823 |
| SCA | Griewank | passed | 64 | 3.608142967955835 |
| SCA | Schwefel | passed | 64 | 1255.2644976522279 |
| SCA | Zakharov | passed | 64 | 19.398983171376518 |
| SCA | Levy | passed | 64 | 5.296834551632221 |
| SCA | Dixon-Price | passed | 64 | 164.7739227368022 |
| SCA | Styblinski-Tang | passed | 64 | -138.42913994187697 |
| SCA | Sum Squares | passed | 64 | 15.454632494935797 |
| SCA | Bent Cigar | passed | 64 | 525258440.7958529 |
| SCA | Discus | passed | 64 | 3112579.0771518485 |
| SCA | Salomon | passed | 64 | 4.072638289320689 |
| SCA | Alpine 1 | passed | 64 | 2.898807289374348 |
| SCA | HappyCat | passed | 64 | 0.8606731539964525 |
| SCA | Elliptic | passed | 64 | 1963220.4689019292 |
| HS | Sphere | passed | 64 | 2529.7351524358364 |
| HS | Rosenbrock | passed | 64 | 897488.5662502942 |
| HS | Rastrigin | passed | 64 | 19.66450409270901 |
| HS | Ackley | passed | 64 | 15.723805634869057 |
| HS | Griewank | passed | 64 | 17.753155341585153 |
| HS | Schwefel | passed | 64 | 815.1675612815388 |
| HS | Zakharov | passed | 64 | 14.603569213744342 |
| HS | Levy | passed | 64 | 2.086467286019247 |
| HS | Dixon-Price | passed | 64 | 656.5099179161114 |
| HS | Styblinski-Tang | passed | 64 | -179.0978362593341 |
| HS | Sum Squares | passed | 64 | 40.766383808716796 |
| HS | Bent Cigar | passed | 64 | 1544790598.2556515 |
| HS | Discus | passed | 64 | 49463.47487432355 |
| HS | Salomon | passed | 64 | 4.675471012016265 |
| HS | Alpine 1 | passed | 64 | 1.4197486333897187 |
| HS | HappyCat | passed | 64 | 0.45928000535840197 |
| HS | Elliptic | passed | 64 | 31659015.130876645 |
| CS | Sphere | passed | 64 | 6461.959949475117 |
| CS | Rosenbrock | passed | 64 | 6074488.016488522 |
| CS | Rastrigin | passed | 64 | 45.29818761680077 |
| CS | Ackley | passed | 64 | 19.197246869983065 |
| CS | Griewank | passed | 64 | 59.02455847952742 |
| CS | Schwefel | passed | 64 | 651.9436298543337 |
| CS | Zakharov | passed | 64 | 60.85897294806068 |
| CS | Levy | passed | 64 | 17.8336915026143 |
| CS | Dixon-Price | passed | 64 | 3721.002083828071 |
| CS | Styblinski-Tang | passed | 64 | -123.93547210877878 |
| CS | Sum Squares | passed | 64 | 127.1094671111488 |
| CS | Bent Cigar | passed | 64 | 2338649918.004195 |
| CS | Discus | passed | 64 | 259538.43445962222 |
| CS | Salomon | passed | 64 | 8.12059811166418 |
| CS | Alpine 1 | passed | 64 | 3.294550444553918 |
| CS | HappyCat | passed | 64 | 0.6462510771265246 |
| CS | Elliptic | passed | 64 | 12282436.621625183 |
| MFO | Sphere | passed | 64 | 1357.033463470469 |
| MFO | Rosenbrock | passed | 64 | 260999.05720397836 |
| MFO | Rastrigin | passed | 64 | 37.15547161739093 |
| MFO | Ackley | passed | 64 | 16.17194392249391 |
| MFO | Griewank | passed | 64 | 13.214895869909187 |
| MFO | Schwefel | passed | 64 | 1191.9686437052103 |
| MFO | Zakharov | passed | 64 | 49.91054966115894 |
| MFO | Levy | passed | 64 | 7.6221066510997755 |
| MFO | Dixon-Price | passed | 64 | 403.10765546011794 |
| MFO | Styblinski-Tang | passed | 64 | -165.58821516107864 |
| MFO | Sum Squares | passed | 64 | 44.86771066856094 |
| MFO | Bent Cigar | passed | 64 | 859183879.4970909 |
| MFO | Discus | passed | 64 | 12470.201542865121 |
| MFO | Salomon | passed | 64 | 4.9278044530647085 |
| MFO | Alpine 1 | passed | 64 | 3.237982111164791 |
| MFO | HappyCat | passed | 64 | 0.8757011136175187 |
| MFO | Elliptic | passed | 64 | 21028096.818562448 |
| SSA | Sphere | passed | 64 | 872.6722502966057 |
| SSA | Rosenbrock | passed | 64 | 49967.0704502473 |
| SSA | Rastrigin | passed | 64 | 23.50645119805223 |
| SSA | Ackley | passed | 64 | 8.50924587790772 |
| SSA | Griewank | passed | 64 | 8.854890738734507 |
| SSA | Schwefel | passed | 64 | 1032.094057635719 |
| SSA | Zakharov | passed | 64 | 28.658006417452743 |
| SSA | Levy | passed | 64 | 1.7834135520005094 |
| SSA | Dixon-Price | passed | 64 | 297.880088390819 |
| SSA | Styblinski-Tang | passed | 64 | -126.39696946155057 |
| SSA | Sum Squares | passed | 64 | 32.40580898719508 |
| SSA | Bent Cigar | passed | 64 | 819922201.9095565 |
| SSA | Discus | passed | 64 | 2597.8962704087426 |
| SSA | Salomon | passed | 64 | 2.8895520673919446 |
| SSA | Alpine 1 | passed | 64 | 3.2942043221051525 |
| SSA | HappyCat | passed | 64 | 1.4962695841964666 |
| SSA | Elliptic | passed | 64 | 1203937.1681693427 |
| ALO | Sphere | passed | 64 | 367.58301895457015 |
| ALO | Rosenbrock | passed | 64 | 8395.715381101181 |
| ALO | Rastrigin | passed | 64 | 26.187724666418877 |
| ALO | Ackley | passed | 64 | 6.35815344560822 |
| ALO | Griewank | passed | 64 | 4.194926818947382 |
| ALO | Schwefel | passed | 64 | 1241.8658952604644 |
| ALO | Zakharov | passed | 64 | 10.365792398625203 |
| ALO | Levy | passed | 64 | 0.3061659239724822 |
| ALO | Dixon-Price | passed | 64 | 84.43487935375992 |
| ALO | Styblinski-Tang | passed | 64 | -164.20433482046582 |
| ALO | Sum Squares | passed | 64 | 9.142029928011105 |
| ALO | Bent Cigar | passed | 64 | 15397002.171609156 |
| ALO | Discus | passed | 64 | 106769.90654171768 |
| ALO | Salomon | passed | 64 | 3.4124144738376394 |
| ALO | Alpine 1 | passed | 64 | 2.1985741262392184 |
| ALO | HappyCat | passed | 64 | 0.641868797482507 |
| ALO | Elliptic | passed | 64 | 1620825.0491287198 |

## Determinism checks

48 repeated-run checks across 3 representative benchmarks.

## Scope and limitations

Passing verifies declared optimum metadata and implementation contracts under this finite smoke protocol. It does not establish convergence quality, statistical superiority, external benchmark certification or scientific validity.
