# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
"""Local algorithm-project workspace and conservative MATLAB-to-Python helper.

User source is stored and syntax-checked, never executed by these endpoints.
"""
from __future__ import annotations

import ast
import json
import keyword
import re
import shutil
import tempfile
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MAX_SOURCE_BYTES = 1_000_000
SLUG = re.compile(r"[^a-zA-Z0-9_-]+")

OPERATORS: dict[str, list[dict[str, str]]] = {
    "initialization": [
        {"id":"uniform_random","name":"Uniform random","description":"Independent uniform samples within bounds."},
        {"id":"latin_hypercube","name":"Latin hypercube sampling","description":"Stratified one-dimensional marginals; requires a design implementation."},
        {"id":"sobol","name":"Sobol sequence","description":"Low-discrepancy quasi-random initialization; requires SciPy QMC."},
        {"id":"halton","name":"Halton sequence","description":"Low-discrepancy radical-inverse sequence; requires SciPy QMC."},
        {"id":"opposition_based","name":"Opposition-based","description":"Generate candidate opposites and select by objective evaluation."},
        {"id":"chaotic_logistic","name":"Logistic chaotic map","description":"Logistic-map sequence; specify seed and scaling."},
        {"id":"good_point_set","name":"Good point set","description":"Structured low-discrepancy design; define exact construction and reference."},
        {"id":"orthogonal","name":"Orthogonal design","description":"Orthogonal-array-based design; requires a declared design strength."},
        {"id":"custom","name":"Custom","description":"User-supplied initialization function."},
    ],
    "selection": ["tournament", "roulette_wheel", "rank", "random", "truncation", "elitist", "custom"],
    "crossover": ["uniform", "arithmetic", "simulated_binary", "blend_alpha", "differential", "custom"],
    "mutation": ["gaussian", "polynomial", "uniform_reset", "differential", "bit_flip", "custom"],
    "boundary_handling": ["clip", "reflect", "random_repair", "periodic", "resample", "custom"],
    "diversity": ["crowding_distance", "fitness_sharing", "niching", "adaptive_restart", "none", "custom"],
    "parameter_adaptation": ["fixed", "linear_decay", "nonlinear_decay", "self_adaptive", "fuzzy", "custom"],
    "local_search": ["none", "coordinate_search", "nelder_mead", "pattern_search", "custom"],
    "constraint_handling": ["feasibility_first", "static_penalty", "adaptive_penalty", "death_penalty", "repair", "custom"],
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _slug(value: str) -> str:
    slug = SLUG.sub("-", value.strip()).strip("-_").lower()
    if not slug:
        raise ValueError("Project name must contain letters or numbers")
    return slug[:64]


class AlgorithmProjectStore:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve() / "user_data" / "algorithm_projects"
        self.root.mkdir(parents=True, exist_ok=True)

    def list(self) -> list[dict[str, Any]]:
        result=[]
        for path in sorted(self.root.iterdir()):
            meta=path/"project.json"
            if path.is_dir() and meta.is_file():
                try: result.append(json.loads(meta.read_text(encoding="utf-8")))
                except (OSError,json.JSONDecodeError): continue
        return result

    def create(self, name: str, description: str = "", base_algorithm: str = "", source_code: str = "") -> dict[str, Any]:
        if not 2 <= len(name.strip()) <= 100: raise ValueError("Project name must contain 2–100 characters")
        if len(source_code.encode("utf-8")) > MAX_SOURCE_BYTES: raise ValueError("Source exceeds 1 MB")
        if source_code: ast.parse(source_code)
        project_id=f"{_slug(name)}-{uuid.uuid4().hex[:8]}"
        folder=self.root/project_id; (folder/"versions").mkdir(parents=True)
        record={"id":project_id,"name":name.strip(),"description":description[:2000],"base_algorithm":base_algorithm,
                "created_at":_now(),"updated_at":_now(),"current_version":"1.0.0","versions":["1.0.0"],
                "components":{},"source_file":"algorithm.py" if source_code else None}
        if source_code:
            (folder/"algorithm.py").write_text(source_code,encoding="utf-8")
            (folder/"versions"/"1.0.0.py").write_text(source_code,encoding="utf-8")
        self._write_meta(folder,record)
        return record

    def get(self, project_id: str) -> dict[str, Any] | None:
        folder=self._folder(project_id)
        path=folder/"project.json"
        if not path.is_file(): return None
        try: return json.loads(path.read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError): return None

    def save_version(self, project_id: str, source_code: str, note: str = "") -> dict[str, Any]:
        record=self.get(project_id)
        if record is None: raise KeyError(project_id)
        if len(source_code.encode("utf-8")) > MAX_SOURCE_BYTES: raise ValueError("Source exceeds 1 MB")
        ast.parse(source_code)
        major,minor,patch=(int(x) for x in record["current_version"].split("."))
        next_version=f"{major}.{minor}.{patch+1}"
        folder=self._folder(project_id); (folder/"versions"/f"{next_version}.py").write_text(source_code,encoding="utf-8")
        (folder/"algorithm.py").write_text(source_code,encoding="utf-8")
        record["current_version"]=next_version; record["versions"].append(next_version); record["updated_at"]=_now()
        record.setdefault("version_notes",{})[next_version]=note[:2000]
        self._write_meta(folder,record)
        return record

    def source(self, project_id: str, version: str | None = None) -> str:
        record=self.get(project_id)
        if record is None: raise KeyError(project_id)
        selected=version or record["current_version"]
        path=self._folder(project_id)/"versions"/f"{selected}.py"
        if not path.is_file(): raise KeyError(selected)
        return path.read_text(encoding="utf-8")

    def set_components(self, project_id: str, components: dict[str, Any]) -> dict[str, Any]:
        record=self.get(project_id)
        if record is None: raise KeyError(project_id)
        unknown=set(components)-set(OPERATORS)
        if unknown: raise ValueError(f"Unknown component categories: {sorted(unknown)}")
        for category, value in components.items():
            allowed={item["id"] for item in OPERATORS[category]} if OPERATORS[category] and isinstance(OPERATORS[category][0],dict) else set(OPERATORS[category])
            if not isinstance(value, str) or value not in allowed:
                raise ValueError(f"Unsupported {category} component: {value}")
        record["components"]=components; record["updated_at"]=_now(); self._write_meta(self._folder(project_id),record)
        return record

    def export_zip(self, project_id: str, destination: Path) -> Path:
        record=self.get(project_id)
        if record is None: raise KeyError(project_id)
        folder=self._folder(project_id)
        with zipfile.ZipFile(destination,"w",zipfile.ZIP_DEFLATED) as archive:
            for path in folder.rglob("*"):
                if path.is_file(): archive.write(path,path.relative_to(folder.parent))
        return destination

    def _folder(self, project_id: str) -> Path:
        if not re.fullmatch(r"[a-z0-9_-]{1,80}",project_id): raise ValueError("Invalid project id")
        folder=(self.root/project_id).resolve()
        if self.root not in folder.parents: raise ValueError("Invalid project path")
        return folder

    @staticmethod
    def _write_meta(folder: Path, record: dict[str, Any]) -> None:
        with tempfile.NamedTemporaryFile("w",encoding="utf-8",dir=folder,delete=False,suffix=".tmp") as handle:
            json.dump(record,handle,ensure_ascii=False,indent=2); tmp=Path(handle.name)
        tmp.replace(folder/"project.json")


_MATLAB_MAP={"zeros":"np.zeros","ones":"np.ones","rand":"rng.random","randn":"rng.standard_normal","eye":"np.eye","pi":"np.pi","inf":"np.inf","NaN":"np.nan","length":"len","numel":"np.size","sum":"np.sum","mean":"np.mean","std":"np.std","sqrt":"np.sqrt","abs":"np.abs","sin":"np.sin","cos":"np.cos","exp":"np.exp","log":"np.log","min":"np.min","max":"np.max","reshape":"np.reshape"}

def convert_matlab_subset(source: str) -> dict[str, Any]:
    """Convert a deliberately small, documented MATLAB subset; never execute it."""
    if len(source.encode("utf-8"))>MAX_SOURCE_BYTES: raise ValueError("MATLAB source exceeds 1 MB")
    warnings=["This is a syntax-assisted subset conversion, not a general MATLAB compiler.",
              "Review array indexing (MATLAB is 1-based), implicit expansion, matrix operators and toolbox calls."]
    out=["\"\"\"Converted from a supported MATLAB subset by MORP. Review before research use.\"\"\"","import numpy as np","rng = np.random.default_rng(2026)",""]
    unsupported=[]; in_function=False; return_name=None
    for number, raw in enumerate(source.splitlines(),1):
        line=raw.strip()
        if not line or line.startswith("%"): continue
        line=re.sub(r"%.*$","",line).strip()
        if not line: continue
        if line.startswith("function "):
            match=re.match(r"function\s+(?:(\w+)\s*=\s*)?(\w+)\s*\((.*?)\)",line)
            if not match: unsupported.append({"line":number,"text":raw,"reason":"Unsupported function declaration"}); continue
            ret,name,args=match.groups(); params=", ".join(a.strip() for a in args.split(",") if a.strip())
            return_name=ret
            out.append(f"def {name}({params}):"); out.append("    # TODO: verify MATLAB/Python indexing and array semantics")
            in_function=True; continue
        if line == "end":
            if in_function and return_name:
                out.append(f"    return {return_name}")
            in_function=False; return_name=None; out.append(""); continue
        if line.endswith(";"): line=line[:-1].strip()
        if line.startswith("%") or line.startswith("..."): continue
        # Convert simple assignment statements only. MATLAB element-wise operators are normalized.
        if re.match(r"^[A-Za-z_]\w*\s*=",line):
            lhs,rhs=line.split("=",1); expr=rhs.strip()
            expr=expr.replace(".^","**").replace("^","**").replace(".*","*").replace("./","/")
            for matlab,python in _MATLAB_MAP.items(): expr=re.sub(rf"\b{matlab}\s*\(",f"{python}(",expr)
            expr=re.sub(r"\[(.*?)\]",lambda m:"np.array(["+m.group(1).replace(";","," )+"])",expr)
            expr=expr.replace("~=","!=").replace("&&","and").replace("||","or")
            indent="    " if in_function else ""
            out.append(f"{indent}{lhs.strip()} = {expr}")
        elif line.startswith("%#" ):
            continue
        else:
            unsupported.append({"line":number,"text":raw,"reason":"Statement is outside the supported subset"})
    if in_function and not source.rstrip().endswith("end"):
        warnings.append("A function block may be missing its closing end statement.")
    code="\n".join(out)+"\n"
    try: ast.parse(code)
    except SyntaxError as exc:
        unsupported.append({"line":exc.lineno,"text":exc.text or "","reason":f"Generated Python syntax error: {exc.msg}"})
    return {"python_code":code,"status":"converted" if not unsupported else "needs_review",
            "unsupported":unsupported,"warnings":warnings,"converted_line_count":len(out),
            "equivalence_status":"not_verified","ai_analysis_status":"not_configured",
            "note":"Numerical equivalence requires paired test vectors and a MATLAB runtime or trusted reference outputs."}


def validate_algorithm_source(source: str) -> dict[str, Any]:
    """Static contract inspection only; it does not import or execute the source."""
    if len(source.encode("utf-8")) > MAX_SOURCE_BYTES: raise ValueError("Source exceeds 1 MB")
    tree=ast.parse(source)
    classes=[]
    for node in tree.body:
        if isinstance(node,ast.ClassDef):
            methods={item.name for item in node.body if isinstance(item,(ast.FunctionDef,ast.AsyncFunctionDef))}
            bases=[ast.unparse(base) for base in node.bases]
            classes.append({"name":node.name,"bases":bases,"has_optimize": "optimize" in methods,
                            "has_constructor": "__init__" in methods})
    compliant=[item for item in classes if item["has_optimize"]]
    return {"syntax_valid":True,"classes":classes,"candidate_classes":compliant,
            "contract_status":"candidate_found" if compliant else "incomplete",
            "execution_status":"not_executed",
            "security_note":"Static AST inspection only. User code is not imported or executed by MORP."}


def generate_composed_algorithm(components: dict[str, Any], class_name: str = "ComposedOptimizer") -> str:
    """Generate an editable optimizer skeleton using the shared operator library."""
    validate_algorithm_source("class _SyntaxProbe:\n    pass\n")
    class_name=re.sub(r"\W+","",class_name) or "ComposedOptimizer"
    if class_name[0].isdigit() or keyword.iskeyword(class_name): class_name="Morp"+class_name
    allowed={key:components.get(key,default) for key,default in {
        "initialization":"uniform_random","selection":"tournament","mutation":"gaussian",
        "boundary_handling":"reflect"}.items()}
    for category,value in allowed.items():
        values=OPERATORS[category]
        ids={item["id"] for item in values} if isinstance(values[0],dict) else set(values)
        if value not in ids: raise ValueError(f"Unsupported {category}: {value}")
    return f'''"""Generated MORP component-composed continuous optimizer.

This is a research starting point, not a validated novel method. Document and
cite any changes, then run controlled benchmarks and ablation studies.
"""
import numpy as np
from time import perf_counter
from metaheuristic_lab.algorithms.base import OptimizationAlgorithm
from metaheuristic_lab.core.evaluation import ObjectiveEvaluator
from metaheuristic_lab.core.result import OptimizationResult
from metaheuristic_lab.operators import initialize, select_index, mutate, repair

class {class_name}(OptimizationAlgorithm):
    name = "{class_name}"
    family = "composed"
    description = "Component-composed optimizer generated by MORP Algorithm Studio."

    def __init__(self, population_size=30, mutation_scale=0.1):
        if population_size < 2: raise ValueError("population_size must be >= 2")
        if mutation_scale < 0: raise ValueError("mutation_scale must be >= 0")
        self.population_size = int(population_size)
        self.mutation_scale = float(mutation_scale)

    def optimize(self, problem, *, seed, max_evals, progress_callback=None):
        rng = np.random.default_rng(seed)
        evaluator = ObjectiveEvaluator(problem, max_evals)
        lower, upper = problem.bounds()
        started = perf_counter()
        population = initialize("{allowed['initialization']}", min(self.population_size, max_evals), lower, upper, rng)
        if len(population) > max_evals: population = population[:max_evals]
        fitness = np.asarray([evaluator.evaluate(x) for x in population], dtype=float)
        if len(population) > self.population_size:
            keep = np.argsort(fitness)[:self.population_size]
            population, fitness = population[keep].copy(), fitness[keep].copy()
        best_index = int(np.argmin(fitness))
        best_x, best_f = population[best_index].copy(), float(fitness[best_index])
        trace = [{{"nfe": evaluator.nfe, "best_so_far": best_f, "population_diversity": None}}]
        while evaluator.remaining:
            parent_index = select_index("{allowed['selection']}", fitness, rng)
            candidate = mutate("{allowed['mutation']}", population[parent_index], lower, upper, rng, scale=self.mutation_scale)
            candidate = repair("{allowed['boundary_handling']}", candidate, lower, upper, rng)
            value = evaluator.evaluate(candidate)
            worst = int(np.argmax(fitness))
            if value < fitness[worst]: population[worst], fitness[worst] = candidate, value
            if value < best_f: best_x, best_f = candidate.copy(), float(value)
            if evaluator.nfe % max(1, max_evals // 100) == 0 or not evaluator.remaining:
                point = {{"nfe": evaluator.nfe, "best_so_far": best_f, "population_diversity": None}}
                trace.append(point)
                if progress_callback: progress_callback({{**point, "max_evals": max_evals}})
        return OptimizationResult(best_x, best_f, evaluator.nfe, perf_counter()-started,
                                  trace, seed, self.name, problem.name,
                                  metadata={{"components": {json.dumps(allowed)}, "mutation_scale": self.mutation_scale}})
'''
