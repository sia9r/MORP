import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from metaheuristic_lab.benchmarks.registry import get_benchmark_registry
from metaheuristic_lab.statistics.nonparametric import wilcoxon_paired, friedman_test

ROOT=Path(__file__).resolve().parents[2]
app=FastAPI(title="MORP API",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=["http://127.0.0.1:5173","http://localhost:5173"],
                   allow_methods=["*"],allow_headers=["*"])

class EvalRequest(BaseModel):
    dimension:int=30
    x:list[float]
class PairRequest(BaseModel):
    a:list[float]
    b:list[float]
class FriedmanRequest(BaseModel):
    samples:list[list[float]]

@app.get("/api/v1/health")
def health(): return {"status":"ok"}
@app.get("/api/v1/meta")
def meta(): return json.loads((ROOT/"configs/project.json").read_text(encoding="utf-8"))
@app.get("/api/v1/algorithms")
def algorithms(): return [{"name":"RandomSearch","role":"smoke-test only","competitive_baseline":False}]
@app.get("/api/v1/benchmarks")
def benchmarks(dimension:int=30):
    if not 2<=dimension<=10000: raise HTTPException(400,"dimension must be 2..10000")
    return [{"name":p.name,"dimension":p.dimension,"family":p.family,
             "lower_bound":p.lower_bound,"upper_bound":p.upper_bound,"optimum":p.optimum}
            for p in get_benchmark_registry(dimension).values()]
@app.post("/api/v1/benchmarks/{name}/evaluate")
def evaluate(name:str,req:EvalRequest):
    reg=get_benchmark_registry(req.dimension)
    if name not in reg: raise HTTPException(404,"Unknown benchmark")
    try: return {"benchmark":name,"fitness":reg[name].evaluate(req.x)}
    except ValueError as e: raise HTTPException(422,str(e)) from e
@app.post("/api/v1/statistics/wilcoxon")
def stats_wilcoxon(req:PairRequest):
    try: return wilcoxon_paired(req.a,req.b)
    except ValueError as e: raise HTTPException(422,str(e)) from e
@app.post("/api/v1/statistics/friedman")
def stats_friedman(req:FriedmanRequest):
    try: return friedman_test(*req.samples)
    except ValueError as e: raise HTTPException(422,str(e)) from e
@app.get("/api/v1/engineering/catalog")
def engineering_catalog():
    return json.loads((ROOT/"src/metaheuristic_lab/engineering/catalog.json").read_text(encoding="utf-8"))
