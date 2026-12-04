import { useEffect, useMemo, useState } from "react";
import {
  Activity, Atom, BarChart3, Boxes, BrainCircuit, Check, Database,
  CheckCircle2, ChevronRight, CircleDot, Clock3, Download, FlaskConical,
  Github, LayoutDashboard, Play, RefreshCw, Settings2, Sigma, SlidersHorizontal,
  Sparkles, Target, Zap,
} from "lucide-react";

type Algorithm = { name: string; family: string; description: string; role: string };
type Benchmark = {
  name: string; family: string; dimension: number;
  lower_bound: number | number[]; upper_bound: number | number[]; optimum: number;
};
type SummaryRow = {
  algorithm: string; function: string; best: number; worst: number; mean: number;
  median: number; std_sample: number; mean_absolute_error: number;
  success_count: number; success_rate: number; runs: number;
  mean_runtime_seconds: number; mean_nfe: number;
};
type Job = {
  job_id: string; experiment_name: string; status: "queued" | "running" | "completed" | "failed";
  progress_percent: number; completed_runs: number; total_runs: number;
  current_algorithm: string | null; current_function: string | null; current_run: number | null;
  current_seed: number | null; current_nfe: number; max_evals: number;
  best_fitness: number | null; runtime_seconds: number | null; output_dir: string;
  files: string[]; summary: SummaryRow[]; error: string | null;
};
type Meta = { name: string; author: string; version: string };

type View = "Overview" | "Experiments" | "Algorithms" | "Benchmarks" | "Statistics";
const API = "/api/v1";

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`);
  return body as T;
}

const fmt = (n: number | null | undefined, digits = 5) =>
  n == null ? "—" : Number(n).toLocaleString(undefined, { maximumFractionDigits: digits });

export default function App() {
  const [meta, setMeta] = useState<Meta>({ name: "MORP", author: "project_author", version: "0.3.0" });
  const [status, setStatus] = useState("Connecting");
  const [view, setView] = useState<View>("Overview");
  const [algorithms, setAlgorithms] = useState<Algorithm[]>([]);
  const [benchmarks, setBenchmarks] = useState<Benchmark[]>([]);

  const [selectedAlgorithms, setSelectedAlgorithms] = useState<string[]>([]);
  const [selectedBenchmarks, setSelectedBenchmarks] = useState<string[]>([]);
  const [dimension, setDimension] = useState(30);
  const [runs, setRuns] = useState(3);
  const [maxEvals, setMaxEvals] = useState(15000);
  const [populationSize, setPopulationSize] = useState(30);
  const [seed, setSeed] = useState(2026);
  const [experimentName, setExperimentName] = useState("baseline_comparison");
  const [successTolerance, setSuccessTolerance] = useState("1e-8");
  const [job, setJob] = useState<Job | null>(null);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");

  const selectedRunCount = selectedAlgorithms.length * selectedBenchmarks.length * runs;
  const isActive = job?.status === "queued" || job?.status === "running";

  useEffect(() => {
    let alive = true;
    Promise.all([
      api<Meta>("/meta"),
      api<{ status: string; version: string }>("/health"),
      api<Algorithm[]>("/algorithms"),
      api<Benchmark[]>(`/benchmarks?dimension=${dimension}`),
      api<Job[]>("/experiments/jobs?limit=10"),
    ]).then(([m, health, a, b, recentJobs]) => {
      if (!alive) return;
      setMeta(m); setStatus(health.status === "ok" ? "API connected" : "API unavailable");
      setAlgorithms(a); setBenchmarks(b);
      setSelectedAlgorithms(a.map(x => x.name));
      setSelectedBenchmarks(b.map(x => x.name));
      if (recentJobs.length > 0) setJob(recentJobs[0]);
    }).catch((e: Error) => {
      if (alive) { setStatus("API offline"); setLoadError(e.message); setError(e.message); }
    });
    return () => { alive = false; };
  }, []);

  useEffect(() => {
    let alive = true;
    api<Benchmark[]>(`/benchmarks?dimension=${dimension}`)
      .then(data => { if (alive) setBenchmarks(data); })
      .catch(() => undefined);
    return () => { alive = false; };
  }, [dimension]);

  useEffect(() => {
    if (!job?.job_id || !isActive) return;
    let alive = true;
    const poll = async () => {
      try {
        const latest = await api<Job>(`/experiments/jobs/${job.job_id}`);
        if (alive) setJob(latest);
      } catch (e) {
        if (alive) setError(e instanceof Error ? e.message : "Could not refresh job status");
      }
    };
    const timer = window.setInterval(poll, 650);
    poll();
    return () => { alive = false; window.clearInterval(timer); };
  }, [job?.job_id, isActive]);

  const nav = [
    ["Overview", LayoutDashboard], ["Experiments", FlaskConical],
    ["Algorithms", BrainCircuit], ["Benchmarks", Boxes], ["Statistics", Sigma],
  ] as const;

  const toggle = (value: string, selected: string[], setter: (v: string[]) => void) => {
    setter(selected.includes(value) ? selected.filter(x => x !== value) : [...selected, value]);
  };

  const startExperiment = async () => {
    setError(""); setStarting(true);
    try {
      const created = await api<Job>("/experiments/jobs", {
        method: "POST",
        body: JSON.stringify({
          algorithms: selectedAlgorithms, benchmarks: selectedBenchmarks,
          dimension, runs, max_evals: maxEvals, population_size: populationSize,
          seed, experiment_name: experimentName,
          success_tolerance: Number(successTolerance),
        }),
      });
      setJob(created); setView("Experiments");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Experiment could not be started");
    } finally { setStarting(false); }
  };

  const refreshCatalog = async () => {
    setError("");
    try {
      const [a, b] = await Promise.all([
        api<Algorithm[]>("/algorithms"), api<Benchmark[]>(`/benchmarks?dimension=${dimension}`),
      ]);
      setAlgorithms(a); setBenchmarks(b);
    } catch (e) { setError(e instanceof Error ? e.message : "Catalog refresh failed"); }
  };

  const groupedSummary = useMemo(() => job?.summary || [], [job?.summary]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-mark"><Atom size={22}/></div><div><b>MORP</b><small>OPTIMIZATION RESEARCH</small></div></div>
        <div className="workspace-chip"><span className="live-dot"/> LOCAL WORKSPACE <span className="version">v{meta.version}</span></div>
        <div className="nav-label">WORKSPACE</div>
        <nav>{nav.map(([label, Icon]) => (
          <button key={label} className={`nav-item ${view === label ? "active" : ""}`} onClick={() => setView(label)}>
            <Icon size={17}/><span>{label}</span>{label === "Experiments" && job?.status === "running" && <i className="nav-live"/>}
          </button>
        ))}</nav>
        <div className="sidebar-bottom">
          <div className="sidebar-note"><Sparkles size={15}/><span>Reproducible by design.<br/>Evidence over assumptions.</span></div>
          <a className="github-link" href="https://github.com/sia9r/MORP" target="_blank" rel="noreferrer"><Github size={15}/> GitHub repository <ChevronRight size={14}/></a>
          <small>© 2026 {meta.author}</small>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs">MORP <ChevronRight size={13}/> <b>{view}</b></div>
          <div className={`api-status ${status === "API connected" ? "ok" : "offline"}`}><span/> {status}</div>
        </header>

        {view === "Overview" && <section className="page-content">
          <div className="eyebrow">SCIENTIFIC COMPUTING ENVIRONMENT / V0.3.0</div>
          <div className="page-title-row"><div><h1>{meta.name} <span>Research Platform</span></h1><p className="lead">Design algorithms. Build controlled experiments. Inspect search behavior. Evaluate evidence.</p></div><button className="primary-button" onClick={() => setView("Experiments")}><Play size={16}/> Open Experiment Studio</button></div>
          <div className="hero-panel"><div className="hero-copy"><span className="hero-tag"><Zap size={13}/> EXPERIMENT STUDIO IS LIVE</span><h2>From algorithm idea<br/>to <em>reproducible evidence.</em></h2><p>Configure a complete algorithm × benchmark × seed experiment matrix, monitor objective evaluations in real time, and export raw results for independent analysis.</p><button className="hero-link" onClick={() => setView("Experiments")}>Configure an experiment <ChevronRight size={16}/></button></div><div className="hero-visual"><div className="orbit orbit-a"/><div className="orbit orbit-b"/><div className="orbit-core"><Atom size={54}/></div><span className="orbit-node node-a"/><span className="orbit-node node-b"/><span className="orbit-node node-c"/></div></div>
          <div className="section-heading"><div><small>PLATFORM SNAPSHOT</small><h3>Research modules</h3></div><span>Modular · Extensible · Reproducible</span></div>
          <div className="module-grid">
            {[[BrainCircuit,"Algorithm Registry","Discover and configure the currently implemented methods"],[Boxes,"Benchmark Catalog","Five executable classical functions in this build"],[FlaskConical,"Experiment Studio","Multi-run execution with live NFE progress"],[Sigma,"Statistical Lab","Paired Wilcoxon and Friedman helpers in the API"],[BarChart3,"Result Archives","Raw runs, convergence traces and summary exports"],[Settings2,"Engineering Lab","Catalog scaffold; executable engineering cases are not yet enabled"]].map(([Icon,title,desc]) => {
              const I = Icon as typeof Activity;
              return <article className="module-card" key={String(title)}><div className="module-icon"><I size={19}/></div><h4>{String(title)}</h4><p>{String(desc)}</p><span>MODULE</span></article>;
            })}
          </div>
          <div className="honesty-note"><CheckCircle2 size={17}/><span>Scientific integrity: CEC suites and engineering problems are not presented as validated or executable until their data, equations, constraints and reference results have been checked.</span></div>
        </section>}

        {view === "Experiments" && <section className="page-content">
          <div className="eyebrow">RESEARCH WORKFLOW / EXPERIMENT ORCHESTRATION</div>
          <div className="page-title-row"><div><h1>Experiment <span>Studio</span></h1><p className="lead">Build a reproducible experiment matrix and monitor every run.</p></div><button className="ghost-button" onClick={refreshCatalog}><RefreshCw size={15}/> Refresh catalog</button></div>

          <div className="studio-grid">
            <div className="studio-main">
              <div className="panel selection-panel">
                <div className="panel-heading"><div><span className="step">01</span><div><h3>Choose algorithms</h3><p>Select one or more registered optimizers.</p></div></div><div className="selection-actions"><button onClick={() => setSelectedAlgorithms(algorithms.map(x => x.name))}>Select all</button><button onClick={() => setSelectedAlgorithms([])}>Clear</button></div></div>
                <div className="choice-grid algorithms-grid">{algorithms.map(a => <label key={a.name} className={`choice-card ${selectedAlgorithms.includes(a.name) ? "checked" : ""}`}><input type="checkbox" checked={selectedAlgorithms.includes(a.name)} onChange={() => toggle(a.name, selectedAlgorithms, setSelectedAlgorithms)}/><span className="custom-check"><Check size={12}/></span><span className="choice-copy"><b>{a.name}</b><small>{a.family} · {a.role}</small><em>{a.description}</em></span><BrainCircuit size={17} className="choice-symbol"/></label>)}</div>
              </div>

              <div className="panel selection-panel">
                <div className="panel-heading"><div><span className="step">02</span><div><h3>Choose benchmarks</h3><p>All functions are instantiated at the selected dimension.</p></div></div><div className="selection-actions"><button onClick={() => setSelectedBenchmarks(benchmarks.map(x => x.name))}>Select all</button><button onClick={() => setSelectedBenchmarks([])}>Clear</button></div></div>
                <div className="choice-grid benchmark-grid">{benchmarks.map(b => <label key={b.name} className={`choice-card benchmark-choice ${selectedBenchmarks.includes(b.name) ? "checked" : ""}`}><input type="checkbox" checked={selectedBenchmarks.includes(b.name)} onChange={() => toggle(b.name, selectedBenchmarks, setSelectedBenchmarks)}/><span className="custom-check"><Check size={12}/></span><span className="choice-copy"><b>{b.name}</b><small>{b.family}</small><em>Bounds: [{String(b.lower_bound)}, {String(b.upper_bound)}] · f*: {fmt(b.optimum, 4)}</em></span><Target size={17} className="choice-symbol"/></label>)}</div>
              </div>

              <div className="panel config-panel">
                <div className="panel-heading"><div><span className="step">03</span><div><h3>Experiment protocol</h3><p>Set the computational budget and reproducibility controls.</p></div></div><SlidersHorizontal size={18} className="muted-icon"/></div>
                <div className="form-grid">
                  <label>Experiment name<input value={experimentName} onChange={e => setExperimentName(e.target.value)} maxLength={64} placeholder="baseline_comparison"/></label>
                  <label>Dimension (D)<input type="number" min={1} max={10000} value={dimension} onChange={e => setDimension(Math.max(1, Number(e.target.value)))}/></label>
                  <label>Independent runs<input type="number" min={1} max={1000} value={runs} onChange={e => setRuns(Math.max(1, Number(e.target.value)))}/></label>
                  <label>Max objective evaluations (NFE)<input type="number" min={1} max={10000000} value={maxEvals} onChange={e => setMaxEvals(Math.max(1, Number(e.target.value)))}/></label>
                  <label>Population size<input type="number" min={2} max={10000} value={populationSize} onChange={e => setPopulationSize(Math.max(2, Number(e.target.value)))}/></label>
                  <label>Base random seed<input type="number" value={seed} onChange={e => setSeed(Number(e.target.value))}/></label>
                  <label>Absolute success tolerance<input value={successTolerance} onChange={e => setSuccessTolerance(e.target.value)} placeholder="1e-8"/></label>
                </div>
                <div className="protocol-foot"><CircleDot size={14}/> Same seed sequence is reused across algorithms for each benchmark to support paired experimental designs.</div>
              </div>

              <div className="launch-row"><div><b>{selectedRunCount.toLocaleString()} total runs</b><small>{selectedAlgorithms.length} algorithms × {selectedBenchmarks.length} functions × {runs} runs</small></div><button className="primary-button launch-button" disabled={starting || !!isActive || !selectedRunCount || !experimentName.trim()} onClick={startExperiment}>{starting ? <RefreshCw size={16} className="spin"/> : <Play size={16}/>} {starting ? "Starting…" : isActive ? "Experiment running" : "Launch experiment"}</button></div>
              {error && <div className="error-banner">{error}</div>}
            </div>

            <aside className="studio-side">
              <div className="panel live-panel">
                <div className="live-panel-top"><div><small>EXECUTION MONITOR</small><h3>Live status</h3></div><span className={`status-pill ${job?.status || "idle"}`}>{job?.status || "idle"}</span></div>
                {!job && <div className="empty-monitor"><div className="empty-icon"><Activity size={25}/></div><b>Ready for execution</b><p>Configure your experiment and launch it. Progress, current NFE and results will appear here.</p></div>}
                {job && <>
                  <div className="progress-number">{fmt(job.progress_percent, 1)}<small>%</small></div>
                  <div className="progress-track"><div className="progress-fill" style={{width: `${Math.min(100, job.progress_percent)}%`}}/></div>
                  <div className="progress-caption"><span>{job.completed_runs} / {job.total_runs} runs completed</span><b>{job.status}</b></div>
                  <div className="monitor-divider"/>
                  <div className="metric-row"><span>Algorithm</span><b>{job.current_algorithm || "—"}</b></div>
                  <div className="metric-row"><span>Benchmark</span><b>{job.current_function || "—"}</b></div>
                  <div className="metric-row"><span>Current run</span><b>{job.current_run ? `${job.current_run} · seed ${job.current_seed}` : "—"}</b></div>
                  <div className="metric-row"><span>Objective calls</span><b className="mono">{fmt(job.current_nfe, 0)} / {fmt(job.max_evals, 0)}</b></div>
                  <div className="metric-row"><span>Current best</span><b className="mono">{fmt(job.best_fitness, 7)}</b></div>
                  {job.status === "failed" && <div className="error-banner compact">{job.error}</div>}
                  {job.status === "completed" && <div className="success-banner"><CheckCircle2 size={16}/> Experiment completed. Outputs are ready.</div>}
                  {job.status === "completed" && <div className="download-list">{job.files.map(file => <a key={file} href={`${API}/experiments/jobs/${job.job_id}/files/${file}`}><Download size={14}/>{file}</a>)}</div>}
                </>}
              </div>
              <div className="panel protocol-card"><div className="mini-icon"><Clock3 size={17}/></div><h4>Reproducibility record</h4><p>Every run stores its seed, best solution, best fitness, NFE and runtime. The experiment configuration is archived as JSON.</p><div className="protocol-tags"><span>SEEDS</span><span>NFE</span><span>RAW CSV</span><span>JSON</span></div></div>
              <div className="panel protocol-card"><div className="mini-icon"><Database size={17}/></div><h4>Local result archive</h4><p>Completed experiment outputs are saved under the project <code>results/</code> directory and remain available after refreshing the browser.</p></div>
            </aside>
          </div>

          {job?.status === "completed" && groupedSummary.length > 0 && <div className="panel results-panel"><div className="section-heading results-heading"><div><small>EXPERIMENT OUTPUT</small><h3>Run summary</h3></div><span>{job.experiment_name} · {job.job_id}</span></div><div className="table-wrap"><table><thead><tr><th>ALGORITHM</th><th>FUNCTION</th><th>BEST</th><th>MEAN</th><th>STD</th><th>SUCCESS</th><th>MEAN TIME</th></tr></thead><tbody>{groupedSummary.map((r, i) => <tr key={`${r.algorithm}-${r.function}-${i}`}><td><b>{r.algorithm}</b></td><td>{r.function}</td><td className="mono">{fmt(r.best, 7)}</td><td className="mono">{fmt(r.mean, 7)}</td><td className="mono">{fmt(r.std_sample, 5)}</td><td>{r.success_count}/{r.runs} <small>({fmt(r.success_rate * 100, 1)}%)</small></td><td>{fmt(r.mean_runtime_seconds, 3)} s</td></tr>)}</tbody></table></div><p className="table-note">Descriptive statistics only. Statistical significance testing and multiple-comparison correction are separate analysis steps.</p></div>}
        </section>}

        {view === "Algorithms" && <section className="page-content"><div className="eyebrow">LIBRARY / OPTIMIZATION METHODS</div><h1>Algorithm <span>Registry</span></h1><p className="lead">Methods currently registered and executable in this build.</p><div className="catalog-grid">{algorithms.map(a => <article className="catalog-card" key={a.name}><div className="module-icon"><BrainCircuit size={19}/></div><h3>{a.name}</h3><span className="catalog-family">{a.family} · {a.role}</span><p>{a.description}</p><button className="text-button" onClick={() => setView("Experiments")}>Use in Experiment Studio <ChevronRight size={14}/></button></article>)}</div><div className="honesty-note"><CheckCircle2 size={17}/> These are the only three optimizers registered in the current core. Other algorithms remain future additions.</div></section>}

        {view === "Benchmarks" && <section className="page-content"><div className="eyebrow">LIBRARY / OBJECTIVE FUNCTIONS</div><div className="page-title-row"><div><h1>Benchmark <span>Catalog</span></h1><p className="lead">Executable classical continuous functions.</p></div><label className="dimension-control">Dimension <input type="number" min={1} max={10000} value={dimension} onChange={e => setDimension(Math.max(1, Number(e.target.value)))}/></label></div><div className="catalog-grid">{benchmarks.map(b => <article className="catalog-card" key={b.name}><div className="module-icon"><Target size={19}/></div><h3>{b.name}</h3><span className="catalog-family">{b.family}</span><p>Search space: [{String(b.lower_bound)}, {String(b.upper_bound)}]<br/>Dimension: {b.dimension}<br/>Reference optimum: {fmt(b.optimum, 6)}</p><button className="text-button" onClick={() => { setSelectedBenchmarks([b.name]); setView("Experiments"); }}>Run this function <ChevronRight size={14}/></button></article>)}</div><div className="honesty-note"><CheckCircle2 size={17}/> CEC suites are not included in this executable catalog until their data mappings and numerical reference checks are validated.</div></section>}

        {view === "Statistics" && <section className="page-content"><div className="eyebrow">ANALYSIS / NON-PARAMETRIC METHODS</div><h1>Statistical <span>Lab</span></h1><p className="lead">Statistical helpers available in the current API.</p><div className="catalog-grid"><article className="catalog-card"><div className="module-icon"><Sigma size={19}/></div><h3>Paired Wilcoxon</h3><p>Available through <code>POST /api/v1/statistics/wilcoxon</code>. Requires paired samples of equal length.</p></article><article className="catalog-card"><div className="module-icon"><BarChart3 size={19}/></div><h3>Friedman test</h3><p>Available through <code>POST /api/v1/statistics/friedman</code>. Requires three or more related treatments across blocks.</p></article></div><div className="honesty-note"><CheckCircle2 size={17}/> Statistical tests are not automatically applied to every experiment. Choose the test according to the experimental design, then report effect sizes and multiplicity adjustments where appropriate.</div></section>}

        <footer className="footer"><span>© 2026 {meta.author} · MORP v{meta.version}</span><span>LOCAL INSTANCE · RESEARCH SOFTWARE</span></footer>
      </main>
    </div>
  );
}
