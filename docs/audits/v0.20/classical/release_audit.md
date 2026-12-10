<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-CLASSICAL-AUDIT-REPORT-V020-0001 -->

# MORP Release Audit

- Status: **PASSED**
- Generated: `2026-12-10T15:39:51.096106+00:00`
- Python: `3.13.5`
- Platform: `Linux-6.18.64-x86_64-with-glibc2.41`

## Protocol

- Dimension: 5
- NFE per optimizer/benchmark case: 64
- Seed: 2026
- Population size: 6
- Plugins included: no

## Summary

| Measure | Count |
|---|---:|
| Benchmark Count | 17 |
| Algorithm Count | 8 |
| Optimum Checks | 17 |
| Optimizer Matrix Checks | 136 |
| Determinism Checks | 24 |
| Total Checks | 177 |
| Passed Checks | 177 |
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
| PSO | Sphere | passed | 64 | 387.5706165313118 |
| PSO | Rosenbrock | passed | 64 | 279865.66014844424 |
| PSO | Rastrigin | passed | 64 | 29.110376546472352 |
| PSO | Ackley | passed | 64 | 16.27913732493363 |
| PSO | Griewank | passed | 64 | 14.55967307273468 |
| PSO | Schwefel | passed | 64 | 885.4276909265482 |
| PSO | Zakharov | passed | 64 | 18.29890625898504 |
| PSO | Levy | passed | 64 | 4.713266404617066 |
| PSO | Dixon-Price | passed | 64 | 316.3388527102474 |
| PSO | Styblinski-Tang | passed | 64 | -173.5045152593644 |
| PSO | Sum Squares | passed | 64 | 27.88673109535335 |
| PSO | Bent Cigar | passed | 64 | 380693231.1559785 |
| PSO | Discus | passed | 64 | 31232.119363537677 |
| PSO | Salomon | passed | 64 | 4.830764298002595 |
| PSO | Alpine 1 | passed | 64 | 3.294550444553918 |
| PSO | HappyCat | passed | 64 | 0.79408878968435 |
| PSO | Elliptic | passed | 64 | 3886471.6919319713 |
| DE | Sphere | passed | 64 | 887.0561676794065 |
| DE | Rosenbrock | passed | 64 | 1600052.2900731105 |
| DE | Rastrigin | passed | 64 | 36.22123584485629 |
| DE | Ackley | passed | 64 | 13.656855408902418 |
| DE | Griewank | passed | 64 | 10.56253625195835 |
| DE | Schwefel | passed | 64 | 1041.7631559404024 |
| DE | Zakharov | passed | 64 | 15.029696097954828 |
| DE | Levy | passed | 64 | 1.9561149774946356 |
| DE | Dixon-Price | passed | 64 | 7.004242493473401 |
| DE | Styblinski-Tang | passed | 64 | -157.5332410780642 |
| DE | Sum Squares | passed | 64 | 9.522695550481407 |
| DE | Bent Cigar | passed | 64 | 649926234.1328746 |
| DE | Discus | passed | 64 | 6477.009893951227 |
| DE | Salomon | passed | 64 | 4.6839227921795 |
| DE | Alpine 1 | passed | 64 | 2.137535407992115 |
| DE | HappyCat | passed | 64 | 0.5773940993927951 |
| DE | Elliptic | passed | 64 | 2687406.9276276496 |
| GWO | Sphere | passed | 64 | 1053.493563148439 |
| GWO | Rosenbrock | passed | 64 | 76587.15295986357 |
| GWO | Rastrigin | passed | 64 | 20.11445820290436 |
| GWO | Ackley | passed | 64 | 12.517801351764117 |
| GWO | Griewank | passed | 64 | 10.148827979672886 |
| GWO | Schwefel | passed | 64 | 1507.4839699485215 |
| GWO | Zakharov | passed | 64 | 3.4651672541905953 |
| GWO | Levy | passed | 64 | 6.882793812513018 |
| GWO | Dixon-Price | passed | 64 | 1523.5015102607736 |
| GWO | Styblinski-Tang | passed | 64 | -188.44691143296444 |
| GWO | Sum Squares | passed | 64 | 34.70199764152059 |
| GWO | Bent Cigar | passed | 64 | 799476426.0734282 |
| GWO | Discus | passed | 64 | 5885.51497093767 |
| GWO | Salomon | passed | 64 | 4.111037928983133 |
| GWO | Alpine 1 | passed | 64 | 1.061656135758163 |
| GWO | HappyCat | passed | 64 | 0.5257074151931611 |
| GWO | Elliptic | passed | 64 | 1873797.4194874922 |
| WOA | Sphere | passed | 64 | 1076.3501778980826 |
| WOA | Rosenbrock | passed | 64 | 24835.935409206966 |
| WOA | Rastrigin | passed | 64 | 15.128084211159404 |
| WOA | Ackley | passed | 64 | 9.8321562740503 |
| WOA | Griewank | passed | 64 | 11.226118439277908 |
| WOA | Schwefel | passed | 64 | 1103.6791575307348 |
| WOA | Zakharov | passed | 64 | 5.4515996270711575 |
| WOA | Levy | passed | 64 | 4.608509416719102 |
| WOA | Dixon-Price | passed | 64 | 4.145872193853858 |
| WOA | Styblinski-Tang | passed | 64 | -162.07432274157162 |
| WOA | Sum Squares | passed | 64 | 20.387535134049255 |
| WOA | Bent Cigar | passed | 64 | 233610455.72595206 |
| WOA | Discus | passed | 64 | 10080.903832085813 |
| WOA | Salomon | passed | 64 | 2.653380680880975 |
| WOA | Alpine 1 | passed | 64 | 1.5261940735861297 |
| WOA | HappyCat | passed | 64 | 0.631368837556775 |
| WOA | Elliptic | passed | 64 | 379333.575172346 |
| ABC | Sphere | passed | 64 | 375.96668748671715 |
| ABC | Rosenbrock | passed | 64 | 247032.41966142788 |
| ABC | Rastrigin | passed | 64 | 33.48509346278758 |
| ABC | Ackley | passed | 64 | 16.167058369471835 |
| ABC | Griewank | passed | 64 | 9.521901424653338 |
| ABC | Schwefel | passed | 64 | 812.9088388812702 |
| ABC | Zakharov | passed | 64 | 24.96182570422837 |
| ABC | Levy | passed | 64 | 1.2034180516547517 |
| ABC | Dixon-Price | passed | 64 | 41.379558613428664 |
| ABC | Styblinski-Tang | passed | 64 | -149.61618255131202 |
| ABC | Sum Squares | passed | 64 | 6.053977497878753 |
| ABC | Bent Cigar | passed | 64 | 214676133.67251998 |
| ABC | Discus | passed | 64 | 26661009.28983164 |
| ABC | Salomon | passed | 64 | 4.350255986953043 |
| ABC | Alpine 1 | passed | 64 | 1.3653579141629666 |
| ABC | HappyCat | passed | 64 | 0.565509721284644 |
| ABC | Elliptic | passed | 64 | 10549739.832886482 |
| GA | Sphere | passed | 64 | 3710.3432068115453 |
| GA | Rosenbrock | passed | 64 | 139517.79669562093 |
| GA | Rastrigin | passed | 64 | 34.21276471774463 |
| GA | Ackley | passed | 64 | 19.066230816612542 |
| GA | Griewank | passed | 64 | 34.30338475005678 |
| GA | Schwefel | passed | 64 | 799.1024783169655 |
| GA | Zakharov | passed | 64 | 27.108192833180876 |
| GA | Levy | passed | 64 | 10.970404032301065 |
| GA | Dixon-Price | passed | 64 | 1781.0177596890792 |
| GA | Styblinski-Tang | passed | 64 | -127.09939217079966 |
| GA | Sum Squares | passed | 64 | 87.02396163558012 |
| GA | Bent Cigar | passed | 64 | 1114389094.1817558 |
| GA | Discus | passed | 64 | 561077.4894963948 |
| GA | Salomon | passed | 64 | 8.12059811166418 |
| GA | Alpine 1 | passed | 64 | 2.3818197730712134 |
| GA | HappyCat | passed | 64 | 1.058861086070944 |
| GA | Elliptic | passed | 64 | 52465855.625141285 |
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

## Determinism checks

24 repeated-run checks across 3 representative benchmarks.

## Scope and limitations

Passing verifies declared optimum metadata and implementation contracts under this finite smoke protocol. It does not establish convergence quality, statistical superiority, external benchmark certification or scientific validity.
