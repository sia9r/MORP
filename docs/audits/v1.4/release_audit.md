<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0
MORP-Project: MORP
MORP-File-ID: MORP-FILE-CLASSICAL-AUDIT-REPORT-V020-0001 -->

# MORP Release Audit

- Status: **PASSED**
- Generated: `2026-12-13T08:37:08.304843+00:00`
- Python: `3.13.5`
- Platform: `Linux-6.18.64-x86_64-with-glibc2.41`

## Protocol

- Dimension: 3
- NFE per optimizer/benchmark case: 32
- Seed: 17
- Population size: 5
- Plugins included: no

## Summary

| Measure | Count |
|---|---:|
| Benchmark Count | 17 |
| Algorithm Count | 29 |
| Optimum Checks | 17 |
| Optimizer Matrix Checks | 493 |
| Determinism Checks | 87 |
| Total Checks | 597 |
| Passed Checks | 597 |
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
| Dixon-Price | passed | 0.0 | 1.355854680848614e-31 |
| Styblinski-Tang | passed | -117.49849711131426 | -117.49849711131426 |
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
| RandomSearch | Sphere | passed | 32 | 329.9763194605256 |
| RandomSearch | Rosenbrock | passed | 32 | 36442.50918082212 |
| RandomSearch | Rastrigin | passed | 32 | 27.613452454113407 |
| RandomSearch | Ackley | passed | 32 | 11.988414334303716 |
| RandomSearch | Griewank | passed | 32 | 3.9395966815860635 |
| RandomSearch | Schwefel | passed | 32 | 720.3470181137207 |
| RandomSearch | Zakharov | passed | 32 | 4.169490245056472 |
| RandomSearch | Levy | passed | 32 | 1.7439503619899088 |
| RandomSearch | Dixon-Price | passed | 32 | 41.76847264017277 |
| RandomSearch | Styblinski-Tang | passed | 32 | -83.8596600971595 |
| RandomSearch | Sum Squares | passed | 32 | 6.945735231175121 |
| RandomSearch | Bent Cigar | passed | 32 | 272088351.4672051 |
| RandomSearch | Discus | passed | 32 | 4454538.721684942 |
| RandomSearch | Salomon | passed | 32 | 2.3088380676604348 |
| RandomSearch | Alpine 1 | passed | 32 | 1.381685938696498 |
| RandomSearch | HappyCat | passed | 32 | 0.7924807099121653 |
| RandomSearch | Elliptic | passed | 32 | 72309556.09315735 |
| PSO | Sphere | passed | 32 | 36.266412351051045 |
| PSO | Rosenbrock | passed | 32 | 29263.950850479236 |
| PSO | Rastrigin | passed | 32 | 13.683759867547145 |
| PSO | Ackley | passed | 32 | 16.154735813522315 |
| PSO | Griewank | passed | 32 | 5.078515193259563 |
| PSO | Schwefel | passed | 32 | 627.0038552899234 |
| PSO | Zakharov | passed | 32 | 3.899805059425778 |
| PSO | Levy | passed | 32 | 2.402546106705578 |
| PSO | Dixon-Price | passed | 32 | 88.0133335648559 |
| PSO | Styblinski-Tang | passed | 32 | -99.86957855974259 |
| PSO | Sum Squares | passed | 32 | 19.282634545080853 |
| PSO | Bent Cigar | passed | 32 | 163808468.08877856 |
| PSO | Discus | passed | 32 | 7935.08699721182 |
| PSO | Salomon | passed | 32 | 0.7031974367558347 |
| PSO | Alpine 1 | passed | 32 | 0.4427863408720896 |
| PSO | HappyCat | passed | 32 | 0.356879514056606 |
| PSO | Elliptic | passed | 32 | 8054055.033711694 |
| DE | Sphere | passed | 32 | 391.451412001885 |
| DE | Rosenbrock | passed | 32 | 1439.7699348557373 |
| DE | Rastrigin | passed | 32 | 4.131530741370987 |
| DE | Ackley | passed | 32 | 11.332047923334498 |
| DE | Griewank | passed | 32 | 4.249791266465548 |
| DE | Schwefel | passed | 32 | 768.7342584494161 |
| DE | Zakharov | passed | 32 | 2.1212420358513864 |
| DE | Levy | passed | 32 | 0.157964334250161 |
| DE | Dixon-Price | passed | 32 | 12.85074193380382 |
| DE | Styblinski-Tang | passed | 32 | -108.50998667005953 |
| DE | Sum Squares | passed | 32 | 6.116854444757827 |
| DE | Bent Cigar | passed | 32 | 1087651.9799676149 |
| DE | Discus | passed | 32 | 875522.7720736704 |
| DE | Salomon | passed | 32 | 0.5635362846644973 |
| DE | Alpine 1 | passed | 32 | 2.469425484582692 |
| DE | HappyCat | passed | 32 | 0.8598257476970379 |
| DE | Elliptic | passed | 32 | 302004.61949008063 |
| GWO | Sphere | passed | 32 | 747.2332591544874 |
| GWO | Rosenbrock | passed | 32 | 106915.94968319814 |
| GWO | Rastrigin | passed | 32 | 9.776715999447383 |
| GWO | Ackley | passed | 32 | 10.432450612358124 |
| GWO | Griewank | passed | 32 | 4.825807130592173 |
| GWO | Schwefel | passed | 32 | 768.7342584494161 |
| GWO | Zakharov | passed | 32 | 4.169490245056472 |
| GWO | Levy | passed | 32 | 4.069853799111617 |
| GWO | Dixon-Price | passed | 32 | 31.904858290234248 |
| GWO | Styblinski-Tang | passed | 32 | -69.66165684463581 |
| GWO | Sum Squares | passed | 32 | 19.305624296481334 |
| GWO | Bent Cigar | passed | 32 | 142293652.81843036 |
| GWO | Discus | passed | 32 | 1437158.6685865396 |
| GWO | Salomon | passed | 32 | 3.833924333942597 |
| GWO | Alpine 1 | passed | 32 | 3.1499572862388865 |
| GWO | HappyCat | passed | 32 | 0.8784888133497264 |
| GWO | Elliptic | passed | 32 | 442878.95303954394 |
| WOA | Sphere | passed | 32 | 128.78407025920325 |
| WOA | Rosenbrock | passed | 32 | 1149.6237476939832 |
| WOA | Rastrigin | passed | 32 | 14.883973965966563 |
| WOA | Ackley | passed | 32 | 12.86375175470742 |
| WOA | Griewank | passed | 32 | 2.4453623587945548 |
| WOA | Schwefel | passed | 32 | 728.566933509301 |
| WOA | Zakharov | passed | 32 | 2.7309253633068877 |
| WOA | Levy | passed | 32 | 0.052841737464545006 |
| WOA | Dixon-Price | passed | 32 | 25.375773558250433 |
| WOA | Styblinski-Tang | passed | 32 | -113.30477742114988 |
| WOA | Sum Squares | passed | 32 | 4.009032909814365 |
| WOA | Bent Cigar | passed | 32 | 51359256.12401944 |
| WOA | Discus | passed | 32 | 15786.811915226 |
| WOA | Salomon | passed | 32 | 1.6215195066135912 |
| WOA | Alpine 1 | passed | 32 | 1.9395101298403952 |
| WOA | HappyCat | passed | 32 | 0.5806164789183905 |
| WOA | Elliptic | passed | 32 | 82440617.53152451 |
| ABC | Sphere | passed | 32 | 1758.4203942242987 |
| ABC | Rosenbrock | passed | 32 | 38319.84333878168 |
| ABC | Rastrigin | passed | 32 | 16.820210176214232 |
| ABC | Ackley | passed | 32 | 16.96753724757349 |
| ABC | Griewank | passed | 32 | 17.348949058790065 |
| ABC | Schwefel | passed | 32 | 645.9448015792652 |
| ABC | Zakharov | passed | 32 | 1.9682452401096628 |
| ABC | Levy | passed | 32 | 2.291117796937602 |
| ABC | Dixon-Price | passed | 32 | 2541.6046629828534 |
| ABC | Styblinski-Tang | passed | 32 | -83.63895882609518 |
| ABC | Sum Squares | passed | 32 | 3.0953442642367275 |
| ABC | Bent Cigar | passed | 32 | 1756677365.7316055 |
| ABC | Discus | passed | 32 | 1744786.9130874046 |
| ABC | Salomon | passed | 32 | 5.536532841053631 |
| ABC | Alpine 1 | passed | 32 | 2.1413240145203245 |
| ABC | HappyCat | passed | 32 | 0.7295661403354561 |
| ABC | Elliptic | passed | 32 | 133482952.52285624 |
| GA | Sphere | passed | 32 | 2553.802683728665 |
| GA | Rosenbrock | passed | 32 | 25757.061958966435 |
| GA | Rastrigin | passed | 32 | 19.503936661873357 |
| GA | Ackley | passed | 32 | 19.00503364084699 |
| GA | Griewank | passed | 32 | 24.08284803076488 |
| GA | Schwefel | passed | 32 | 768.7342584494161 |
| GA | Zakharov | passed | 32 | 4.169490245056472 |
| GA | Levy | passed | 32 | 4.561797093085109 |
| GA | Dixon-Price | passed | 32 | 5676.3597089563145 |
| GA | Styblinski-Tang | passed | 32 | -89.25263105551323 |
| GA | Sum Squares | passed | 32 | 71.36322990971414 |
| GA | Bent Cigar | passed | 32 | 2347389322.523345 |
| GA | Discus | passed | 32 | 206415915.0080036 |
| GA | Salomon | passed | 32 | 6.099585905879595 |
| GA | Alpine 1 | passed | 32 | 2.5288174422541343 |
| GA | HappyCat | passed | 32 | 0.7424892399174967 |
| GA | Elliptic | passed | 32 | 28911316.04726764 |
| SA | Sphere | passed | 32 | 618.8808584057715 |
| SA | Rosenbrock | passed | 32 | 637.69120575785 |
| SA | Rastrigin | passed | 32 | 24.74083115351209 |
| SA | Ackley | passed | 32 | 11.253063378637815 |
| SA | Griewank | passed | 32 | 2.7063714573653552 |
| SA | Schwefel | passed | 32 | 844.6614314196718 |
| SA | Zakharov | passed | 32 | 1.6823328508172677 |
| SA | Levy | passed | 32 | 2.480199853927882 |
| SA | Dixon-Price | passed | 32 | 16.92602338831263 |
| SA | Styblinski-Tang | passed | 32 | -89.64106005208568 |
| SA | Sum Squares | passed | 32 | 6.6833846645531585 |
| SA | Bent Cigar | passed | 32 | 265501868.54176056 |
| SA | Discus | passed | 32 | 5828760.254870226 |
| SA | Salomon | passed | 32 | 2.3130270295348954 |
| SA | Alpine 1 | passed | 32 | 1.8589565100119838 |
| SA | HappyCat | passed | 32 | 0.7849551518257165 |
| SA | Elliptic | passed | 32 | 4794395.967259479 |
| HSO | Sphere | passed | 32 | 473.8578939303135 |
| HSO | Rosenbrock | passed | 32 | 403.5165261799465 |
| HSO | Rastrigin | passed | 32 | 15.60789805087561 |
| HSO | Ackley | passed | 32 | 15.696745532407537 |
| HSO | Griewank | passed | 32 | 1.7509688949515352 |
| HSO | Schwefel | passed | 32 | 497.15459256027634 |
| HSO | Zakharov | passed | 32 | 4.169490245056472 |
| HSO | Levy | passed | 32 | 0.2876500372572581 |
| HSO | Dixon-Price | passed | 32 | 2.57031802274015 |
| HSO | Styblinski-Tang | passed | 32 | -67.25816825905608 |
| HSO | Sum Squares | passed | 32 | 19.397889763396872 |
| HSO | Bent Cigar | passed | 32 | 6721948.705208164 |
| HSO | Discus | passed | 32 | 3553.2512302954356 |
| HSO | Salomon | passed | 32 | 5.144046846744364 |
| HSO | Alpine 1 | passed | 32 | 1.414064692035085 |
| HSO | HappyCat | passed | 32 | 1.1390786033207516 |
| HSO | Elliptic | passed | 32 | 6616928.230895875 |
| BPBO | Sphere | passed | 32 | 30.90614209660611 |
| BPBO | Rosenbrock | passed | 32 | 256.96870344992647 |
| BPBO | Rastrigin | passed | 32 | 7.943480453352599 |
| BPBO | Ackley | passed | 32 | 7.2702980047196775 |
| BPBO | Griewank | passed | 32 | 1.438093030560088 |
| BPBO | Schwefel | passed | 32 | 515.7988894842737 |
| BPBO | Zakharov | passed | 32 | 0.06756827406959251 |
| BPBO | Levy | passed | 32 | 0.5032668823769423 |
| BPBO | Dixon-Price | passed | 32 | 2.329884848014607 |
| BPBO | Styblinski-Tang | passed | 32 | -82.50596223607988 |
| BPBO | Sum Squares | passed | 32 | 0.7039533032032805 |
| BPBO | Bent Cigar | passed | 32 | 7996893.400164541 |
| BPBO | Discus | passed | 32 | 794.042757855226 |
| BPBO | Salomon | passed | 32 | 1.2213185184331243 |
| BPBO | Alpine 1 | passed | 32 | 0.6167163339147741 |
| BPBO | HappyCat | passed | 32 | 0.6980755235486572 |
| BPBO | Elliptic | passed | 32 | 94910.6148157836 |
| DMOA | Sphere | passed | 32 | 2937.436271160489 |
| DMOA | Rosenbrock | passed | 32 | 58254.20286024483 |
| DMOA | Rastrigin | passed | 32 | 12.066375740831191 |
| DMOA | Ackley | passed | 32 | 19.001998944687767 |
| DMOA | Griewank | passed | 32 | 27.60661326091227 |
| DMOA | Schwefel | passed | 32 | 736.3248286225106 |
| DMOA | Zakharov | passed | 32 | 3.543880449364805 |
| DMOA | Levy | passed | 32 | 5.4996191352034955 |
| DMOA | Dixon-Price | passed | 32 | 2606.628752267276 |
| DMOA | Styblinski-Tang | passed | 32 | -94.33750137510532 |
| DMOA | Sum Squares | passed | 32 | 79.03590165835061 |
| DMOA | Bent Cigar | passed | 32 | 2731022909.955169 |
| DMOA | Discus | passed | 32 | 206416298.641591 |
| DMOA | Salomon | passed | 32 | 6.099585905879595 |
| DMOA | Alpine 1 | passed | 32 | 1.8006544322367326 |
| DMOA | HappyCat | passed | 32 | 1.0024419879549682 |
| DMOA | Elliptic | passed | 32 | 4978942.982730622 |
| SO | Sphere | passed | 32 | 326.3501412430627 |
| SO | Rosenbrock | passed | 32 | 856.8055681991834 |
| SO | Rastrigin | passed | 32 | 8.993489848711949 |
| SO | Ackley | passed | 32 | 10.203950757037676 |
| SO | Griewank | passed | 32 | 3.796195318917246 |
| SO | Schwefel | passed | 32 | 736.5369746302443 |
| SO | Zakharov | passed | 32 | 4.081466165958071 |
| SO | Levy | passed | 32 | 1.0615548534805315 |
| SO | Dixon-Price | passed | 32 | 79.82180636300319 |
| SO | Styblinski-Tang | passed | 32 | -71.37955742359942 |
| SO | Sum Squares | passed | 32 | 3.395267466118316 |
| SO | Bent Cigar | passed | 32 | 95889018.98002237 |
| SO | Discus | passed | 32 | 3353834.4307444105 |
| SO | Salomon | passed | 32 | 1.7123855033319444 |
| SO | Alpine 1 | passed | 32 | 2.034782736740338 |
| SO | HappyCat | passed | 32 | 1.0835595390648292 |
| SO | Elliptic | passed | 32 | 15613043.408376632 |
| HO | Sphere | passed | 32 | 0.7153746279641586 |
| HO | Rosenbrock | passed | 32 | 16.77721242881498 |
| HO | Rastrigin | passed | 32 | 13.432904121959844 |
| HO | Ackley | passed | 32 | 2.924293482156149 |
| HO | Griewank | passed | 32 | 0.5116444712837516 |
| HO | Schwefel | passed | 32 | 715.1811862231261 |
| HO | Zakharov | passed | 32 | 0.05645757920029686 |
| HO | Levy | passed | 32 | 0.06683574794726015 |
| HO | Dixon-Price | passed | 32 | 1.473124298173917 |
| HO | Styblinski-Tang | passed | 32 | -89.92596850487799 |
| HO | Sum Squares | passed | 32 | 0.07849227039268286 |
| HO | Bent Cigar | passed | 32 | 111852.10548070373 |
| HO | Discus | passed | 32 | 63678.354625368054 |
| HO | Salomon | passed | 32 | 0.5183554235041645 |
| HO | Alpine 1 | passed | 32 | 0.033306290748306246 |
| HO | HappyCat | passed | 32 | 1.1390786033207516 |
| HO | Elliptic | passed | 32 | 724.2376727897422 |
| MSA | Sphere | passed | 32 | 19.88271537234302 |
| MSA | Rosenbrock | passed | 32 | 352.34140381722744 |
| MSA | Rastrigin | passed | 32 | 10.243019556741736 |
| MSA | Ackley | passed | 32 | 3.917626424980551 |
| MSA | Griewank | passed | 32 | 1.2623697268034584 |
| MSA | Schwefel | passed | 32 | 603.0351462663277 |
| MSA | Zakharov | passed | 32 | 0.021906939998561498 |
| MSA | Levy | passed | 32 | 0.9445030134233728 |
| MSA | Dixon-Price | passed | 32 | 2.4787063686978734 |
| MSA | Styblinski-Tang | passed | 32 | -84.84063561125392 |
| MSA | Sum Squares | passed | 32 | 0.3432176764803097 |
| MSA | Bent Cigar | passed | 32 | 12396943.068532798 |
| MSA | Discus | passed | 32 | 3668408.3298185943 |
| MSA | Salomon | passed | 32 | 0.8858041593511139 |
| MSA | Alpine 1 | passed | 32 | 0.07146668697230989 |
| MSA | HappyCat | passed | 32 | 0.9391070523710101 |
| MSA | Elliptic | passed | 32 | 1011335.6165683531 |
| POA | Sphere | passed | 32 | 1145.203238631588 |
| POA | Rosenbrock | passed | 32 | 106915.94968319814 |
| POA | Rastrigin | passed | 32 | 19.59030157182654 |
| POA | Ackley | passed | 32 | 18.907457907657538 |
| POA | Griewank | passed | 32 | 11.358879980665899 |
| POA | Schwefel | passed | 32 | 753.0012033724165 |
| POA | Zakharov | passed | 32 | 4.08067454123346 |
| POA | Levy | passed | 32 | 0.5812637251590189 |
| POA | Dixon-Price | passed | 32 | 46.25545517169631 |
| POA | Styblinski-Tang | passed | 32 | -72.84975069263778 |
| POA | Sum Squares | passed | 32 | 12.665103096478344 |
| POA | Bent Cigar | passed | 32 | 35176445.67109163 |
| POA | Discus | passed | 32 | 62722246.23702315 |
| POA | Salomon | passed | 32 | 3.525023937076394 |
| POA | Alpine 1 | passed | 32 | 1.360616585959249 |
| POA | HappyCat | passed | 32 | 1.061858354841469 |
| POA | Elliptic | passed | 32 | 542376.8430957188 |
| GFA | Sphere | passed | 32 | 1622.5557798493887 |
| GFA | Rosenbrock | passed | 32 | 1148.2655647249214 |
| GFA | Rastrigin | passed | 32 | 17.119687425396172 |
| GFA | Ackley | passed | 32 | 17.11442408299409 |
| GFA | Griewank | passed | 32 | 15.745912806923092 |
| GFA | Schwefel | passed | 32 | 710.6074563064101 |
| GFA | Zakharov | passed | 32 | 0.8200544932114566 |
| GFA | Levy | passed | 32 | 2.2416711644178884 |
| GFA | Dixon-Price | passed | 32 | 5.304570022009986 |
| GFA | Styblinski-Tang | passed | 32 | -71.48649849706976 |
| GFA | Sum Squares | passed | 32 | 0.9687210863067829 |
| GFA | Bent Cigar | passed | 32 | 58669229.287013836 |
| GFA | Discus | passed | 32 | 400405.08652666747 |
| GFA | Salomon | passed | 32 | 2.440147598433297 |
| GFA | Alpine 1 | passed | 32 | 1.8089849653980368 |
| GFA | HappyCat | passed | 32 | 0.25982686097691216 |
| GFA | Elliptic | passed | 32 | 2316835.2116861786 |
| KLA | Sphere | passed | 32 | 2937.436271160489 |
| KLA | Rosenbrock | passed | 32 | 106915.94968319814 |
| KLA | Rastrigin | passed | 32 | 34.03777865384679 |
| KLA | Ackley | passed | 32 | 19.54921110597148 |
| KLA | Griewank | passed | 32 | 27.60661326091227 |
| KLA | Schwefel | passed | 32 | 715.1811862231261 |
| KLA | Zakharov | passed | 32 | 4.169490245056472 |
| KLA | Levy | passed | 32 | 1.8875474671443906 |
| KLA | Dixon-Price | passed | 32 | 5676.3597089563145 |
| KLA | Styblinski-Tang | passed | 32 | -67.25816825935713 |
| KLA | Sum Squares | passed | 32 | 79.03590165835061 |
| KLA | Bent Cigar | passed | 32 | 2731022909.955169 |
| KLA | Discus | passed | 32 | 23532445.778392173 |
| KLA | Salomon | passed | 32 | 6.099585905879595 |
| KLA | Alpine 1 | passed | 32 | 6.209911092616615 |
| KLA | HappyCat | passed | 32 | 1.1390786033187994 |
| KLA | Elliptic | passed | 32 | 8564591.768912256 |
| PySOA | Sphere | passed | 32 | 3.4331332032549104 |
| PySOA | Rosenbrock | passed | 32 | 150.23970535088148 |
| PySOA | Rastrigin | passed | 32 | 8.719190339755315 |
| PySOA | Ackley | passed | 32 | 1.9541858424241068 |
| PySOA | Griewank | passed | 32 | 0.8209835505958597 |
| PySOA | Schwefel | passed | 32 | 650.4829196482237 |
| PySOA | Zakharov | passed | 32 | 0.06106134633244792 |
| PySOA | Levy | passed | 32 | 0.5699274037107992 |
| PySOA | Dixon-Price | passed | 32 | 0.6986901265141882 |
| PySOA | Styblinski-Tang | passed | 32 | -84.39595127853701 |
| PySOA | Sum Squares | passed | 32 | 0.3135629292440477 |
| PySOA | Bent Cigar | passed | 32 | 1285331.290668346 |
| PySOA | Discus | passed | 32 | 45314.02037837838 |
| PySOA | Salomon | passed | 32 | 0.2586611023141131 |
| PySOA | Alpine 1 | passed | 32 | 0.5620447716635066 |
| PySOA | HappyCat | passed | 32 | 0.575190230751787 |
| PySOA | Elliptic | passed | 32 | 71291.85533118426 |
| TS | Sphere | passed | 32 | 5056.112969666128 |
| TS | Rosenbrock | passed | 32 | 4118419.191481642 |
| TS | Rastrigin | passed | 32 | 31.21915429021478 |
| TS | Ackley | passed | 32 | 20.141651288396016 |
| TS | Griewank | passed | 32 | 45.69942129974928 |
| TS | Schwefel | passed | 32 | 644.1987864558836 |
| TS | Zakharov | passed | 32 | 73.47571695553458 |
| TS | Levy | passed | 32 | 1.6619020959742903 |
| TS | Dixon-Price | passed | 32 | 12267.163953634603 |
| TS | Styblinski-Tang | passed | 32 | -75.58601773228797 |
| TS | Sum Squares | passed | 32 | 54.73415972816634 |
| TS | Bent Cigar | passed | 32 | 483162778.7817951 |
| TS | Discus | passed | 32 | 114505150.1599725 |
| TS | Salomon | passed | 32 | 7.325706070780346 |
| TS | Alpine 1 | passed | 32 | 3.861372379092767 |
| TS | HappyCat | passed | 32 | 0.944451800349607 |
| TS | Elliptic | passed | 32 | 6991545.181344102 |
| COVIDOA | Sphere | passed | 32 | 391.8965104361702 |
| COVIDOA | Rosenbrock | passed | 32 | 30559.728580671206 |
| COVIDOA | Rastrigin | passed | 32 | 22.46552236778175 |
| COVIDOA | Ackley | passed | 32 | 12.451091908159338 |
| COVIDOA | Griewank | passed | 32 | 4.533714070731369 |
| COVIDOA | Schwefel | passed | 32 | 485.03058680367985 |
| COVIDOA | Zakharov | passed | 32 | 4.169490245056472 |
| COVIDOA | Levy | passed | 32 | 0.3206903213997279 |
| COVIDOA | Dixon-Price | passed | 32 | 31.299114270798 |
| COVIDOA | Styblinski-Tang | passed | 32 | -90.44251836221474 |
| COVIDOA | Sum Squares | passed | 32 | 7.522571941118251 |
| COVIDOA | Bent Cigar | passed | 32 | 187339278.22623387 |
| COVIDOA | Discus | passed | 32 | 14317843.097117685 |
| COVIDOA | Salomon | passed | 32 | 2.4316193069548064 |
| COVIDOA | Alpine 1 | passed | 32 | 1.0276036969451119 |
| COVIDOA | HappyCat | passed | 32 | 0.787465382388614 |
| COVIDOA | Elliptic | passed | 32 | 14529517.121711768 |
| xSCMA-ES | Sphere | passed | 32 | 507.4776405159282 |
| xSCMA-ES | Rosenbrock | passed | 32 | 5173.60480988279 |
| xSCMA-ES | Rastrigin | passed | 32 | 28.19660574787632 |
| xSCMA-ES | Ackley | passed | 32 | 11.778466536019229 |
| xSCMA-ES | Griewank | passed | 32 | 5.928601237863261 |
| xSCMA-ES | Schwefel | passed | 32 | 777.2533433547959 |
| xSCMA-ES | Zakharov | passed | 32 | 5.66830007601745 |
| xSCMA-ES | Levy | passed | 32 | 1.6370122873759159 |
| xSCMA-ES | Dixon-Price | passed | 32 | 160.6426183533731 |
| xSCMA-ES | Styblinski-Tang | passed | 32 | -93.98516960183011 |
| xSCMA-ES | Sum Squares | passed | 32 | 24.966323260176516 |
| xSCMA-ES | Bent Cigar | passed | 32 | 240093947.0113736 |
| xSCMA-ES | Discus | passed | 32 | 1334137.4509331286 |
| xSCMA-ES | Salomon | passed | 32 | 3.0857103493989584 |
| xSCMA-ES | Alpine 1 | passed | 32 | 1.29657621855441 |
| xSCMA-ES | HappyCat | passed | 32 | 0.7605762137455259 |
| xSCMA-ES | Elliptic | passed | 32 | 130611.70926799544 |
| FA | Sphere | passed | 32 | 125.67166429165678 |
| FA | Rosenbrock | passed | 32 | 764.6022339965691 |
| FA | Rastrigin | passed | 32 | 11.386806005864116 |
| FA | Ackley | passed | 32 | 6.2328814576316915 |
| FA | Griewank | passed | 32 | 2.0712130101472828 |
| FA | Schwefel | passed | 32 | 768.7342584494161 |
| FA | Zakharov | passed | 32 | 0.7429890663827419 |
| FA | Levy | passed | 32 | 0.23125204118814235 |
| FA | Dixon-Price | passed | 32 | 2.8540160926023184 |
| FA | Styblinski-Tang | passed | 32 | -94.05616000217236 |
| FA | Sum Squares | passed | 32 | 1.606061684623366 |
| FA | Bent Cigar | passed | 32 | 12124401.419813173 |
| FA | Discus | passed | 32 | 88054.60666368189 |
| FA | Salomon | passed | 32 | 1.4303630064992108 |
| FA | Alpine 1 | passed | 32 | 2.118352490261218 |
| FA | HappyCat | passed | 32 | 0.41899863354037675 |
| FA | Elliptic | passed | 32 | 2655738.25950825 |
| BA | Sphere | passed | 32 | 1350.5247837065936 |
| BA | Rosenbrock | passed | 32 | 34.21368497629486 |
| BA | Rastrigin | passed | 32 | 12.261610547679812 |
| BA | Ackley | passed | 32 | 18.392618723910537 |
| BA | Griewank | passed | 32 | 9.880345176658283 |
| BA | Schwefel | passed | 32 | 726.8279019029452 |
| BA | Zakharov | passed | 32 | 1.1482208784986356 |
| BA | Levy | passed | 32 | 1.073854501712498 |
| BA | Dixon-Price | passed | 32 | 1808.7654221813218 |
| BA | Styblinski-Tang | passed | 32 | -87.20413362846747 |
| BA | Sum Squares | passed | 32 | 40.36569628005929 |
| BA | Bent Cigar | passed | 32 | 1723158643.5861895 |
| BA | Discus | passed | 32 | 2608.4799682053404 |
| BA | Salomon | passed | 32 | 5.301289410321796 |
| BA | Alpine 1 | passed | 32 | 1.702511870432159 |
| BA | HappyCat | passed | 32 | 0.8046838864732584 |
| BA | Elliptic | passed | 32 | 3595822.2288896036 |
| SCA | Sphere | passed | 32 | 1314.3553919785168 |
| SCA | Rosenbrock | passed | 32 | 18929.59856633124 |
| SCA | Rastrigin | passed | 32 | 12.950634252675943 |
| SCA | Ackley | passed | 32 | 16.812577093361348 |
| SCA | Griewank | passed | 32 | 8.266321548104141 |
| SCA | Schwefel | passed | 32 | 755.4011701829213 |
| SCA | Zakharov | passed | 32 | 4.169490245056472 |
| SCA | Levy | passed | 32 | 1.3551946257387648 |
| SCA | Dixon-Price | passed | 32 | 520.0245027486469 |
| SCA | Styblinski-Tang | passed | 32 | -96.1521737752478 |
| SCA | Sum Squares | passed | 32 | 30.93073904669432 |
| SCA | Bent Cigar | passed | 32 | 647686697.5928926 |
| SCA | Discus | passed | 32 | 65207040.6554558 |
| SCA | Salomon | passed | 32 | 4.2909049036777045 |
| SCA | Alpine 1 | passed | 32 | 2.006775209351802 |
| SCA | HappyCat | passed | 32 | 0.7738274705383263 |
| SCA | Elliptic | passed | 32 | 20673336.574964315 |
| HS | Sphere | passed | 32 | 991.988098346734 |
| HS | Rosenbrock | passed | 32 | 44795.10937907712 |
| HS | Rastrigin | passed | 32 | 12.963957997034306 |
| HS | Ackley | passed | 32 | 14.895545379553198 |
| HS | Griewank | passed | 32 | 9.658624751336154 |
| HS | Schwefel | passed | 32 | 730.4330522116471 |
| HS | Zakharov | passed | 32 | 1.6452716772222646 |
| HS | Levy | passed | 32 | 4.1091741958256485 |
| HS | Dixon-Price | passed | 32 | 124.54450489504465 |
| HS | Styblinski-Tang | passed | 32 | -78.46322063490916 |
| HS | Sum Squares | passed | 32 | 21.31353409874953 |
| HS | Bent Cigar | passed | 32 | 714931991.7257729 |
| HS | Discus | passed | 32 | 144393102.82049382 |
| HS | Salomon | passed | 32 | 3.3586957530340724 |
| HS | Alpine 1 | passed | 32 | 3.2146307704152486 |
| HS | HappyCat | passed | 32 | 1.1261079520615733 |
| HS | Elliptic | passed | 32 | 70558457.0218835 |
| CS | Sphere | passed | 32 | 2199.521073383505 |
| CS | Rosenbrock | passed | 32 | 15305.322419760405 |
| CS | Rastrigin | passed | 32 | 23.54742794229414 |
| CS | Ackley | passed | 32 | 19.12660352453095 |
| CS | Griewank | passed | 32 | 20.597184989273863 |
| CS | Schwefel | passed | 32 | 756.8141211024368 |
| CS | Zakharov | passed | 32 | 2.8140419239045396 |
| CS | Levy | passed | 32 | 3.852356191541298 |
| CS | Dixon-Price | passed | 32 | 222.99840579767087 |
| CS | Styblinski-Tang | passed | 32 | -77.64346803329022 |
| CS | Sum Squares | passed | 32 | 57.679027666787846 |
| CS | Bent Cigar | passed | 32 | 47817853.62425373 |
| CS | Discus | passed | 32 | 4454538.721684942 |
| CS | Salomon | passed | 32 | 5.549493181102799 |
| CS | Alpine 1 | passed | 32 | 3.6848690652274083 |
| CS | HappyCat | passed | 32 | 0.9863694907134646 |
| CS | Elliptic | passed | 32 | 16236027.028290177 |
| MFO | Sphere | passed | 32 | 812.6782754886996 |
| MFO | Rosenbrock | passed | 32 | 68866.45340578415 |
| MFO | Rastrigin | passed | 32 | 28.93974764344429 |
| MFO | Ackley | passed | 32 | 13.99069124379211 |
| MFO | Griewank | passed | 32 | 8.432151681700494 |
| MFO | Schwefel | passed | 32 | 768.7342584494161 |
| MFO | Zakharov | passed | 32 | 4.163690766101631 |
| MFO | Levy | passed | 32 | 5.4996191352034955 |
| MFO | Dixon-Price | passed | 32 | 416.58617569218325 |
| MFO | Styblinski-Tang | passed | 32 | -99.66676951251402 |
| MFO | Sum Squares | passed | 32 | 27.89417382145666 |
| MFO | Bent Cigar | passed | 32 | 618431248.8851146 |
| MFO | Discus | passed | 32 | 97670.87780092217 |
| MFO | Salomon | passed | 32 | 3.1055263090386074 |
| MFO | Alpine 1 | passed | 32 | 1.6063982433834578 |
| MFO | HappyCat | passed | 32 | 0.5972621371214528 |
| MFO | Elliptic | passed | 32 | 2639819.1488592355 |
| SSA | Sphere | passed | 32 | 2342.9812167900573 |
| SSA | Rosenbrock | passed | 32 | 18265.4658356072 |
| SSA | Rastrigin | passed | 32 | 18.11489714148234 |
| SSA | Ackley | passed | 32 | 18.518176865115247 |
| SSA | Griewank | passed | 32 | 21.99149582018428 |
| SSA | Schwefel | passed | 32 | 723.0253747962659 |
| SSA | Zakharov | passed | 32 | 3.971084438293729 |
| SSA | Levy | passed | 32 | 3.2792602312567998 |
| SSA | Dixon-Price | passed | 32 | 420.6729053589927 |
| SSA | Styblinski-Tang | passed | 32 | -82.72517316501197 |
| SSA | Sum Squares | passed | 32 | 40.0380223744655 |
| SSA | Bent Cigar | passed | 32 | 489362438.32894236 |
| SSA | Discus | passed | 32 | 120435559.94020396 |
| SSA | Salomon | passed | 32 | 5.455921488663708 |
| SSA | Alpine 1 | passed | 32 | 3.1520539949834085 |
| SSA | HappyCat | passed | 32 | 0.7603057449891819 |
| SSA | Elliptic | passed | 32 | 3739204.4640959324 |
| ALO | Sphere | passed | 32 | 119.04889215186512 |
| ALO | Rosenbrock | passed | 32 | 464.1127455532276 |
| ALO | Rastrigin | passed | 32 | 8.627672166028098 |
| ALO | Ackley | passed | 32 | 3.7704561668708974 |
| ALO | Griewank | passed | 32 | 1.0316903647454592 |
| ALO | Schwefel | passed | 32 | 744.719368082963 |
| ALO | Zakharov | passed | 32 | 0.21503568742769122 |
| ALO | Levy | passed | 32 | 0.23636250085534077 |
| ALO | Dixon-Price | passed | 32 | 2.16094770805192 |
| ALO | Styblinski-Tang | passed | 32 | -115.36727326625828 |
| ALO | Sum Squares | passed | 32 | 0.4184782546525376 |
| ALO | Bent Cigar | passed | 32 | 8412331.61418716 |
| ALO | Discus | passed | 32 | 26549.268602782333 |
| ALO | Salomon | passed | 32 | 0.4532598003401175 |
| ALO | Alpine 1 | passed | 32 | 1.069775939636314 |
| ALO | HappyCat | passed | 32 | 0.2969394434771611 |
| ALO | Elliptic | passed | 32 | 8734331.531845933 |

## Determinism checks

87 repeated-run checks across 3 representative benchmarks.

## Scope and limitations

Passing verifies declared optimum metadata and implementation contracts under this finite smoke protocol. It does not establish convergence quality, statistical superiority, external benchmark certification or scientific validity.
