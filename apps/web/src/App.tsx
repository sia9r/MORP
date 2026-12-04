import {useEffect,useState} from "react"; import {Activity,Atom,BrainCircuit,Boxes,FlaskConical,Sigma,Settings2,BookOpen, Github} from "lucide-react";
type Bench={name:string;family:string;lower_bound:number;upper_bound:number;optimum:number};
export default function App(){
 const [meta,setMeta]=useState({name:"MORP",author:"sia9r",version:"0.2.0"});
 const [bench,setBench]=useState<Bench[]>([]); const [status,setStatus]=useState("Connecting");
 useEffect(()=>{fetch("/api/v1/meta").then(r=>r.json()).then(setMeta).catch(()=>setStatus("API offline"));
 fetch("/api/v1/health").then(r=>r.json()).then(()=>setStatus("API connected")).catch(()=>setStatus("API offline"));
 fetch("/api/v1/benchmarks?dimension=30").then(r=>r.json()).then(setBench).catch(()=>{});},[]);
 const modules=[[BrainCircuit,"Algorithm Lab","Algorithm registry, versions, original and improved variants"],[Boxes,"Benchmark Lab","Classical functions and validated CEC adapters"],[Settings2,"Engineering Lab","Constrained engineering optimization"],[FlaskConical,"Experiment Studio","Protocols, seeds, raw runs and reproducibility"],[Sigma,"Statistical Lab","Wilcoxon, Friedman, post-hoc tests and effect sizes"],[BookOpen,"Research Reports","Figures, tables and publication-ready reports"]] as const;
 return <div className="layout"><aside><div className="logo"><Atom/> <span>MORP<br/><small>OPTIMIZATION RESEARCH</small></span></div><div className="local">● LOCAL WORKSPACE</div><p className="label">WORKSPACE</p>{["Overview","Algorithms","Benchmarks","Engineering","Experiments","Statistics","Visualizations","Reports"].map((x,i)=><div className={"nav "+(!i?"selected":"")} key={x}><Activity size={16}/>{x}</div>)}<div className="sidefoot">FOUNDATION BUILD · v{meta.version}</div></aside>
 <main><header><span>Workspace / Overview</span><span className="status">● {status}</span></header><section><div className="eyebrow">SCIENTIFIC COMPUTING ENVIRONMENT</div><h1>{meta.name}</h1><p className="intro">A unified workspace for algorithm design, benchmark evaluation, statistical analysis, and reproducible optimization research.</p>
 <div className="hero"><div><span className="tag">RESEARCH ENVIRONMENT</span><h2>From algorithm idea<br/>to <em>scientific evidence.</em></h2><p>Design experiments, inspect optimization behavior, compare methods, and build reproducible workflows in one place.</p></div><div className="atom"><Atom size={76}/></div></div>
 <div className="heading"><div><small>PLATFORM MODULES</small><h3>Research workspace</h3></div><span>Modular · Extensible · Reproducible</span></div>
 <div className="grid">{modules.map(([Icon,title,desc])=><article key={title}><div className="ico"><Icon/></div><h4>{title}</h4><p>{desc}</p><small>FOUNDATION MODULE</small></article>)}</div>
 <div className="heading"><div><small>BENCHMARK CATALOG</small><h3>Classical functions · D = 30</h3></div></div>
 <div className="table"><div className="tr th"><b>FUNCTION</b><b>FAMILY</b><b>BOUNDS</b><b>OPTIMUM</b></div>{bench.map(b=><div className="tr" key={b.name}><b>{b.name}</b><span>{b.family}</span><span>[{b.lower_bound}, {b.upper_bound}]</span><span>{b.optimum}</span></div>)}</div>
 <div className="note">✓ CEC suites and engineering problems will be marked validated only after their equations, data, constraints, and reference results have been checked.</div>
 <footer>© 2026 {meta.author}<a href="https://github.com" target="_blank"><Github size={14}/> GitHub</a><span>LOCAL INSTANCE</span></footer></section></main></div>
}