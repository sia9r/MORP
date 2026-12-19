import { useEffect, useState } from "react";
import { Activity, Archive, Bell, CheckCircle2, ClipboardCheck, Cpu, ListOrdered, RefreshCw, ShieldCheck, Waves } from "lucide-react";

const API = "/api/v1";
async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API}${path}`);
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`);
  return body as T;
}
type QueueState = { items: Array<{queue_id:string;status:string;job_id?:string;note?:string;error?:string}>; queued:number; running:number; interrupted:number };
type ResourceState = {cpu_percent:number|null;memory_percent:number|null;memory_used_bytes:number|null;memory_total_bytes:number|null;disk_free_bytes:number;platform:string;note?:string};
type EventRow = {event_id:string;timestamp:string;kind:string;message:string;details:Record<string,unknown>};
type Validation = {algorithms:Array<{algorithm:string;status:string;validation_level:string;evidence:string}>;levels:string[];warning:string};
export default function ResearchOperationsCenter() {
  const [queue,setQueue]=useState<QueueState|null>(null);
  const [resources,setResources]=useState<ResourceState|null>(null);
  const [events,setEvents]=useState<EventRow[]>([]);
  const [validation,setValidation]=useState<Validation|null>(null);
  const [error,setError]=useState("");
  const refresh=async()=>{
    try {
      const [q,r,e,v]=await Promise.all([
        request<QueueState>("/operations/queue"),
        request<ResourceState>("/operations/resources"),
        request<EventRow[]>("/operations/notifications"),
        request<Validation>("/operations/algorithm-validation")
      ]);
      setQueue(q);setResources(r);setEvents(e);setValidation(v);setError("");
    } catch(e) {setError(e instanceof Error?e.message:"Could not load operations status");}
  };
  useEffect(()=>{void refresh();const id=window.setInterval(()=>void refresh(),5000);return()=>window.clearInterval(id);},[]);
  const bytes=(n:number|null)=>n==null?"Unavailable":`${(n/1024/1024/1024).toFixed(1)} GB`;
  return <section className="page-content">
    <div className="eyebrow">RESEARCH OPERATIONS / AUTOMATION & REPRODUCIBILITY</div>
    <div className="page-title-row"><div><h1>Research <span>Operations</span></h1><p className="lead">Queue, recover, validate, monitor and package scientific experiments.</p></div><button className="ghost-button" onClick={()=>void refresh()}><RefreshCw size={15}/> Refresh</button></div>
    {error&&<div className="error-banner">{error}</div>}
    <div className="module-grid">
      <article className="panel"><div className="panel-heading"><ListOrdered/><div><h3>Experiment Queue</h3><p>Sequential background execution of queued experiments.</p></div></div><div className="metric-row"><b>{queue?.queued??"—"}</b><span>Queued</span><b>{queue?.running??"—"}</b><span>Running</span></div><p className="muted">Queue is persisted locally. Interrupted active jobs can be explicitly restarted from the beginning.</p></article>
      <article className="panel"><div className="panel-heading"><RefreshCw/><div><h3>Automatic Recovery</h3><p>Queue-state recovery after application restart.</p></div></div><div className="metric-row"><b>{queue?.interrupted??"—"}</b><span>Interrupted items</span></div><p className="muted">Mid-iteration optimizer checkpoints are not yet supported; MORP will not claim to resume a run at an unrecorded iteration.</p></article>
      <article className="panel"><div className="panel-heading"><ClipboardCheck/><div><h3>Scientific Preflight</h3><p>Configuration and matrix checks before launch.</p></div></div><p className="muted">Use the Experiment Studio Preview/Plan before launch. The API also exposes POST /operations/preflight.</p></article>
      <article className="panel"><div className="panel-heading"><Archive/><div><h3>Reproducibility Package</h3><p>Integrity-hashed experiment output bundle.</p></div></div><p className="muted">Completed jobs expose a ZIP package through /operations/jobs/{'{job_id}'}/reproducibility.</p></article>
      <article className="panel"><div className="panel-heading"><Waves/><div><h3>Advanced Convergence</h3><p>Convergence statistics from saved run traces.</p></div></div><p className="muted">Completed jobs expose /operations/jobs/{'{job_id}'}/convergence. Diversity is reported only when recorded by the runner.</p></article>
      <article className="panel"><div className="panel-heading"><ShieldCheck/><div><h3>Algorithm Validation Center</h3><p>Evidence levels, not unsupported quality claims.</p></div></div><p className="muted">{validation?.algorithms.length??"—"} registered algorithms. Current inventory level is registry availability; further evidence must come from tests and reference vectors.</p></article>
      <article className="panel"><div className="panel-heading"><Bell/><div><h3>Smart Notifications</h3><p>Local event log for queue and job status changes.</p></div></div><div className="event-list">{events.slice(0,5).map(e=><div key={e.event_id}><b>{e.message}</b><small>{new Date(e.timestamp).toLocaleString()}</small></div>)}</div></article>
      <article className="panel"><div className="panel-heading"><Cpu/><div><h3>Resource Monitor</h3><p>Live host CPU, memory and disk telemetry.</p></div></div><div className="metric-row"><b>{resources?.cpu_percent==null?"—":`${resources.cpu_percent.toFixed(0)}%`}</b><span>CPU</span><b>{resources?.memory_percent==null?"—":`${resources.memory_percent.toFixed(0)}%`}</b><span>RAM</span></div><p className="muted">RAM used: {bytes(resources?.memory_used_bytes??null)} / {bytes(resources?.memory_total_bytes??null)} · Free disk: {bytes(resources?.disk_free_bytes??null)}</p></article>
    </div>
    <div className="panel"><div className="panel-heading"><Activity/><div><h3>Validation inventory</h3><p>{validation?.warning??"Loading evidence inventory…"}</p></div></div><div className="event-list">{validation?.algorithms.slice(0,12).map(row=><div key={row.algorithm}><b>{row.algorithm}</b><small>{row.validation_level} · {row.evidence}</small></div>)}</div></div>
  </section>;
}
