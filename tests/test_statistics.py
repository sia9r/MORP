from metaheuristic_lab.statistics.nonparametric import wilcoxon_paired,friedman_test,holm_adjust

def test_wilcoxon():
    r=wilcoxon_paired([1,2,3,4,5],[2,3,4,5,6]); assert 0<=r["p_value"]<=1

def test_friedman():
    r=friedman_test([1,2,3,4],[2,3,4,5],[4,5,6,7]); assert r["n_treatments"]==3

def test_holm():
    p=holm_adjust([.03,.001,.02]); assert len(p)==3 and all(0<=v<=1 for v in p)
