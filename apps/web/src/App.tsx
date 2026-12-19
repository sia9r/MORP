// SPDX-FileCopyrightText: 2026 sia9r
// SPDX-License-Identifier: Apache-2.0
// MORP-Project: MORP
// MORP-File-ID: MORP-FILE-583E6388855EF5C3

import { useEffect, useMemo, useState } from "react";
import { localizeNode, tr } from "./i18n";
import AlgorithmStudio from "./components/AlgorithmStudio";
import ResearchOperationsCenter from "./components/ResearchOperationsCenter";
import {
  Activity, Atom, BarChart3, Boxes, BrainCircuit, Check, Database,
  CheckCircle2, ChevronRight, CircleDot, Clock3, Download, FlaskConical,
  LayoutDashboard, Play, RefreshCw, Settings2, Sigma, SlidersHorizontal,
  Target, Zap, Save, Copy, Trash2, Search, BookOpen, Code2,
  GitCompare, LineChart, Trophy, FileText, Layers, ShieldCheck, Fingerprint, Wrench,
  FileCheck2, ClipboardCheck, AlertTriangle, Network, Microscope, Gauge, Workflow, Plug,
} from "lucide-react";
import {
  CommandPalette, OverviewMetrics, WorkspaceSidebar, WorkspaceToolbar,
  type WorkspaceNavItem, type WorkspacePage,
} from "./components/WorkspaceChrome";

type AlgorithmParameter = {
  key: string; label: string; type: "integer" | "number" | "boolean" | "string" | "select";
  default: number | boolean | string; value: number | boolean | string;
  min?: number; max?: number; step?: number; options?: (string | number)[];
  description: string;
};
type Algorithm = {
  id: string; name: string; display_name?: string; base_algorithm: string; family: string;
  description: string; role: string; equation: string; update_rule: string;
  pseudocode: string[]; complexity: string; scientific_note: string;
  parameters: AlgorithmParameter[]; is_custom: boolean; source?: string;
};
type Benchmark = {
  name: string; family: string; dimension: number;
  lower_bound: number; upper_bound: number; optimum: number;
  lower_bounds?: number[]; upper_bounds?: number[];
  provider?: string; provider_license?: string;
  equation: string; description: string; landscape: string;
  separability: string; convexity: string; smoothness: string;
  optimum_position: string; visualization_bounds: [number, number];
  plot_note: string; is_executable: boolean; suite: string; suite_id?: string;
  cec_year?: number | null; function_id?: number | null; track?: string | null;
  track_id?: string | null; tags?: string[]; tag_sources?: Record<string, string>;
};
type SurfaceData = {
  name: string; dimension: number; resolution: number;
  x_axis: number[]; y_axis: number[]; z_grid: number[][];
  plot_bounds: [number, number]; minimum: number; maximum: number;
  fixed_coordinate: number; fixed_coordinates_text: string;
  slice_definition: string;
};
type SummaryRow = {
  algorithm: string; function: string; dimension?: number; best: number; worst: number; mean: number;
  median: number; std_sample: number; mean_absolute_error: number;
  success_count: number; success_rate: number; runs: number;
  mean_runtime_seconds: number; mean_nfe: number;
};
type Job = {
  job_id: string; experiment_name: string; study_type?: string;
  status: "queued" | "running" | "completed" | "failed";
  progress_percent: number; completed_runs: number; total_runs: number;
  current_algorithm: string | null; current_function: string | null; current_dimension?: number | null; dimensions?: number[]; current_run: number | null;
  current_seed: number | null; current_nfe: number; max_evals: number;
  best_fitness: number | null; runtime_seconds: number | null; output_dir: string;
  files: string[]; summary: SummaryRow[]; error: string | null;
};
type BenchmarkSuite = {
  id: string; name: string; status: string; is_executable: boolean;
  function_count: number; dimension: number | string; provider: string;
  license_note: string; install_hint?: string; suite_id?: string; family?: string;
  provider_version?: string | null; discovered_count?: number;
  skipped_count?: number; source?: string;
  dimension_options?: number[]; dimension_note?: string;
};
type BenchmarkTagDefinition = {
  id: string; group: string; label: string; value: string; description: string;
};
type CecCatalog = {
  provider: { available: boolean; distribution: string; version: string; license: string };
  selected_years: number[]; functions: Benchmark[]; tracks: string[];
  track_metadata_available: boolean; track_note: string;
  diagnostics: { suite: string; status: string; function_count: number; discovered_count?: number; skipped_count?: number; message?: string }[];
};
type Meta = { name: string; author: string; version: string };
type ProvenanceManifest = {
  schema_version: string;
  created_at_utc: string;
  project: { name: string; author: string; version: string; license: string };
  artifact: { type: string; file_count: number; total_size_bytes: number; hash_algorithm: string; merkle_root: string; content_id: string };
  context?: Record<string, unknown>;
};
type ProvenanceVerification = {
  status: string;
  integrity_valid: boolean;
  manifest_present: boolean;
  files_checked: number;
  changed_files: string[];
  missing_files: string[];
  unexpected_files: string[];
  merkle_root: string | null;
  signature_present: boolean;
  signature_valid: boolean | null;
  identity_trusted: boolean | null;
  signer_key_id?: string | null;
  message?: string;
  manifest?: ProvenanceManifest;
};
type ProjectProvenance = { status: string; integrity_scope: string; manifest: ProvenanceManifest };
type ProvenanceJobRow = { job: Job; verification: ProvenanceVerification };
type ReportJobRow = {
  job: Job;
  report_available: boolean;
  report_id: string | null;
  pdf_sha256: string | null;
  integrity_valid: boolean | null;
};
type ReportVerification = {
  status: string;
  integrity_valid: boolean;
  report_id: string | null;
  pdf_valid: boolean;
  qr_valid: boolean;
  source_merkle_root?: string | null;
  report_merkle_root?: string | null;
  signature_present?: boolean;
  signature_valid?: boolean | null;
  identity_trusted?: boolean | null;
  message?: string;
};
type ReportGeneration = {
  report_id: string;
  files: string[];
  pdf_sha256: string;
  source_merkle_root: string;
  report_merkle_root: string;
  signed: boolean;
};


type ExperimentPlanCell = {
  algorithm_id: string; base_algorithm: string; benchmark: string; suite: string | null;
  dimension: number; runs: number; status: "ready" | "incompatible"; reasons: string[];
};
type ExperimentPlan = {
  schema_version: string; is_valid: boolean; dimensions: number[]; algorithms: string[];
  benchmarks: string[];
  counts: { algorithm_count: number; benchmark_count: number; dimension_count: number;
    matrix_cells: number; ready_cells: number; incompatible_cells: number; runs_per_cell: number;
    total_runs: number; max_evals_per_run: number; aggregate_nfe_budget: number };
  matrix: ExperimentPlanCell[]; issues: { algorithm_id?: string; benchmark?: string; dimension?: number; scope?: string; reasons: string[] }[];
  execution_note: string;
};
type AnalyticsPoint = {
  nfe: number; mean_best: number; median_best: number; q25_best: number; q75_best: number;
  mean_diversity: number | null; q25_diversity: number | null; q75_diversity: number | null;
  diversity_runs: number;
};
type AnalyticsCurve = {
  benchmark: string; algorithm_id: string; algorithm: string; runs: number;
  diversity_available: boolean; points: AnalyticsPoint[];
};
type AnalyticsSummaryRow = {
  algorithm_id: string; algorithm: string; benchmark: string; runs: number;
  best_fitness: number; worst_fitness: number; mean_fitness: number; median_fitness: number;
  std_fitness: number; mean_ci: { lower: number; upper: number; confidence: number; n: number };
  success_count: number; success_rate: number;
  mean_runtime_seconds: number; benchmark_rank: number;
};
type AnalyticsPayload = {
  experiment_name: string; study_type: string;
  protocol: { algorithm_count: number; benchmark_count: number; runs: number; dimension: number;
    max_evals: number; seed_policy: string };
  algorithms: { id: string; name: string }[];
  benchmarks: string[];
  summary: AnalyticsSummaryRow[];
  overall_ranking: { algorithm_id: string; algorithm: string; average_rank: number;
    benchmarks_ranked: number; rank: number }[];
  friedman: { benchmark: string; algorithms: string[]; n_treatments: number; n_blocks: number;
    degrees_of_freedom: number | null; statistic: number | null; kendall_w: number | null;
    p_value: number | null; note: string | null }[];
  pairwise: { benchmark: string; algorithm_a: string; algorithm_b: string; n: number; n_nonzero: number | null;
    mean_difference_a_minus_b: number; median_difference_a_minus_b: number;
    statistic: number | null; p_value: number | null; p_value_holm: number | null;
    rank_biserial: number | null; cohen_dz: number | null; hedges_gz: number | null;
    mean_difference_ci: { lower: number; upper: number; confidence: number; n: number } }[];
  curves: AnalyticsCurve[];
  diversity_definition: string;
  warnings: string[];
};

type EngineeringVariable = {
  name: string; lower: number; upper: number; kind: string; step?: number | null;
  unit?: string; description?: string;
};
type EngineeringConstraint = {
  name: string; sense: string; scale: number; description: string;
};
type EngineeringProblemInfo = {
  id: string; name: string; category: string; summary: string; description: string;
  reference: string; objective_name: string; variables: EngineeringVariable[];
  constraints: EngineeringConstraint[]; objectives: string[]; variable_count: number;
  constraint_count: number; problem_type: string; is_executable: boolean; custom?: boolean;
};
type EngineeringParetoPoint = {
  objectives: Record<string, number>; decision_variables: Record<string, number>;
  constraint_values: Record<string, number>; total_violation: number; feasible: boolean;
};
type EngineeringResult = {
  problem_id: string; problem_name: string; algorithm?: string; seed: number;
  nfe: number; runtime_seconds?: number; objective?: number;
  objectives?: Record<string, number>; decision_variables?: Record<string, number>;
  constraint_values?: Record<string, number>; normalized_violations?: Record<string, number>;
  total_violation?: number; feasible?: boolean; penalized_fitness?: number;
  penalty?: { method: string; factor: number };
  pareto_front?: EngineeringParetoPoint[]; front_size?: number;
  feasible_front_available?: boolean; artifact_id?: string; scientific_note?: string;
};

type ResearchStudyType = "sensitivity" | "tuning" | "interaction" | "ablation" | "robustness";
type ResearchGroup = {
  variant_id: string; label: string; parameters: Record<string, number>;
  effective_parameters: Record<string, number>;
  runs: number; best_fitness: number; worst_fitness: number; mean_fitness: number;
  median_fitness: number; std_fitness: number;
  mean_ci: { n: number; confidence: number; lower: number; upper: number };
  success_count: number; success_rate: number; mean_runtime_seconds: number; mean_nfe: number;
};
type ResearchStudyResult = {
  study_id: string; study_type: ResearchStudyType; algorithm: string; benchmark: string;
  protocol: { dimension: number; max_evals: number; population_size: number;
    runs_per_variant: number; base_seed: number; seed_policy: string; workers: number;
    confidence_level: number };
  variant_count: number; task_count: number; groups: ResearchGroup[];
  analysis: Record<string, any>; scientific_cautions: string[];
};
type ResearchStudyResponse = {
  study_id: string; status: string; result: ResearchStudyResult;
  artifact_manifest?: { file_count: number; merkle_root: string; content_id: string };
};
type View = WorkspacePage;
type WorkflowConfig = {
  algorithms: string[]; benchmarks: string[]; dimension: number; dimensions?: number[];
  algorithm_parameters?: Record<string, Record<string, number | boolean | string>>;
  runs: number; max_evals: number; population_size: number; seed: number;
  experiment_name: string; success_tolerance?: number;
};
type WorkflowPreset = {
  id: string; name: string; description: string; tags: string[];
  config: WorkflowConfig; schema_version: string; created_at: string; updated_at: string;
};
type PluginRecord = {
  id: string; name: string; kind: "algorithms" | "benchmarks" | "engineering";
  entry_point_group: string; entry_point: string; distribution?: string | null;
  version?: string | null; license?: string | null; summary?: string | null;
  enabled: boolean; status: "enabled" | "disabled"; activation: string;
};
type PluginSuiteRecord = {
  id: string; name: string; family?: string; status: string; is_executable: boolean;
  function_count: number; provider: string; provider_version?: string | null;
  license_note: string; install_hint?: string; source?: string;
};
type PluginManagerResponse = {
  plugins: PluginRecord[];
  benchmark_suites: PluginSuiteRecord[];
  algorithm_plugins: { plugin: string; status: string; message: string }[];
  benchmark_plugins: { plugin: string; kind?: string; status: string; message: string }[];
  engineering_plugins: { plugin: string; status: string; message: string }[];
  management: { install_supported: boolean; activation_policy: string; policy_storage: string };
};

const viewLabelsFa: Record<View, string> = {
  Overview: "نمای کلی", Experiments: "آزمایش‌ها", Algorithms: "الگوریتم‌ها",
  Benchmarks: "بنچمارک‌ها", Engineering: "بهینه‌سازی مهندسی", "Research Lab": "آزمایشگاه پژوهش", "Algorithm Studio": "استودیوی الگوریتم",
  Statistics: "تحلیل آماری", Analytics: "تحلیل نتایج", Ablation: "تحلیل مؤلفه‌ها",
  Reports: "گزارش‌های پژوهشی", "Research Operations": "مدیریت عملیات پژوهش", Provenance: "منشأ و تمامیت", Workflows: "کتابخانه گردش‌کارها", Plugins: "مدیریت افزونه‌ها",
};
const DEFAULT_CEC_YEARS = [2005, 2008, 2010, 2013, 2014, 2015, 2017, 2019, 2020, 2021, 2022] as const;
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


const researchSpecTemplates: Record<ResearchStudyType, string> = {
  sensitivity: JSON.stringify({ parameter: "social", values: [0.5, 1, 2, 3] }, null, 2),
  tuning: JSON.stringify({
    parameter_space: { inertia_start: [0.7, 0.9, 1.1], inertia_end: [0.2, 0.4], cognitive: [1, 2], social: [1, 2] },
    trials: 12,
  }, null, 2),
  interaction: JSON.stringify({
    parameter_a: "cognitive", values_a: [1, 2],
    parameter_b: "social", values_b: [1, 2],
  }, null, 2),
  ablation: JSON.stringify({
    variants: [
      { id: "baseline", label: "Baseline", parameters: {} },
      { id: "no_cognitive", label: "No cognitive component", parameters: { cognitive: 0 } },
      { id: "no_social", label: "No social component", parameters: { social: 0 } },
    ],
  }, null, 2),
  robustness: JSON.stringify({
    parameters: { inertia_start: 0.9, inertia_end: 0.4, cognitive: 2, social: 2 },
    seeds: [2026, 2027, 2028, 2029, 2030, 2031],
  }, null, 2),
};


function heatColor(value: number, min: number, max: number): string {
  const ratio = max > min
    ? Math.log1p(Math.max(0, value - min)) / Math.log1p(max - min)
    : 0;
  const hue = 190 - ratio * 145;
  const lightness = 17 + ratio * 31;
  return `hsl(${hue} 72% ${lightness}%)`;
}

function FunctionPlot({
  surface, mode, compact = false, locale = "en",
}: {
  surface: SurfaceData; mode: "heatmap" | "surface"; compact?: boolean; locale?: "en" | "fa";
}) {
  const [rotation, setRotation] = useState(34);
  const rows = surface.z_grid.length;
  const cols = surface.z_grid[0]?.length || 0;
  const flat = surface.z_grid.flat();
  const min = flat.length ? Math.min(...flat) : 0;
  const max = flat.length ? Math.max(...flat) : 1;

  if (!rows || !cols) return <div className="plot-empty">{tr("No surface data available.", locale)}</div>;

  if (mode === "heatmap") {
    const width = 480;
    const height = 270;
    const cellW = width / cols;
    const cellH = height / rows;
    return (
      <div className={`function-plot ${compact ? "compact" : ""}`}>
        <svg viewBox={`0 0 ${width} ${height}`} role="img"
          aria-label={`${surface.name} ${locale === "fa" ? "چشم‌انداز دوبعدی تابع هدف" : "two-dimensional objective landscape"}`}>
          <rect width={width} height={height} rx="8" fill="#0b1623"/>
          {surface.z_grid.map((line, j) => line.map((value, i) => (
            <rect key={`${i}-${j}`} x={i * cellW} y={height - (j + 1) * cellH}
              width={cellW + 0.5} height={cellH + 0.5}
              fill={heatColor(value, min, max)} />
          )))}
          <path d={`M0 ${height - 1} H${width}`} stroke="#6b8798" strokeWidth="1"/>
          <path d="M1 0 V270" stroke="#6b8798" strokeWidth="1"/>
          <text x="8" y="16" fill="#d9e8ef" fontSize="10">x₂</text>
          <text x="455" y="258" fill="#d9e8ef" fontSize="10">x₁</text>
        </svg>
        <div className="plot-legend"><span>{tr("Lower objective", locale)}</span><i/><span>{tr("Higher objective", locale)}</span></div>
        {!compact && <div className="plot-range">{tr("Plot window:", locale)} [{fmt(surface.plot_bounds[0], 3)}, {fmt(surface.plot_bounds[1], 3)}] · {tr("min", locale)} {fmt(min, 5)} · {tr("max", locale)} {fmt(max, 5)}</div>}
      </div>
    );
  }

  const width = 480;
  const height = 290;
  const maxLog = Math.log1p(Math.max(0, max - min));
  const project = (i: number, j: number, value: number): [number, number] => {
    const nx = (i / Math.max(1, cols - 1) - 0.5) * 2;
    const ny = (j / Math.max(1, rows - 1) - 0.5) * 2;
    const angle = rotation * Math.PI / 180;
    const rx = nx * Math.cos(angle) - ny * Math.sin(angle);
    const ry = nx * Math.sin(angle) + ny * Math.cos(angle);
    const z = maxLog > 0 ? Math.log1p(Math.max(0, value - min)) / maxLog : 0;
    return [width / 2 + rx * 150, 178 + ry * 48 - z * 112];
  };
  const polygons = [];
  for (let j = 0; j < rows - 1; j++) {
    for (let i = 0; i < cols - 1; i++) {
      const corners = [
        project(i, j, surface.z_grid[j][i]),
        project(i + 1, j, surface.z_grid[j][i + 1]),
        project(i + 1, j + 1, surface.z_grid[j + 1][i + 1]),
        project(i, j + 1, surface.z_grid[j + 1][i]),
      ];
      const avg = (
        surface.z_grid[j][i] + surface.z_grid[j][i + 1] +
        surface.z_grid[j + 1][i + 1] + surface.z_grid[j + 1][i]
      ) / 4;
      polygons.push(
        <polygon key={`${i}-${j}`} points={corners.map(p => p.join(",")).join(" ")}
          fill={heatColor(avg, min, max)} stroke="#254b58" strokeWidth=".55" opacity=".96"/>
      );
    }
  }

  return (
    <div className={`function-plot ${compact ? "compact" : ""}`}>
      <svg viewBox={`0 0 ${width} ${height}`} role="img"
        aria-label={`${surface.name} ${locale === "fa" ? "سطح سه‌بعدی تابع هدف" : "three-dimensional objective surface"}`}>
        <rect width={width} height={height} rx="8" fill="#0b1623"/>
        {polygons}
        <path d="M55 247 L430 247" stroke="#7894a4" strokeWidth="1"/>
        <path d="M55 247 L55 28" stroke="#7894a4" strokeWidth="1"/>
        <text x="433" y="252" fill="#c6d9e2" fontSize="10">x₁</text>
        <text x="36" y="24" fill="#c6d9e2" fontSize="10">f(x)</text>
        <text x="244" y="278" fill="#8da7b7" fontSize="10" textAnchor="middle">x₂ · isometric projection</text>
      </svg>
      {!compact && <label className="rotation-control">
        <span>{tr("Rotate surface", locale)}</span>
        <input type="range" min={0} max={90} value={rotation}
          onChange={event => setRotation(Number(event.target.value))}/>
        <b>{rotation}°</b>
      </label>}
      {!compact && <div className="plot-range">{tr("Log-scaled height for visibility · raw objective values are retained in the API.", locale)}</div>}
    </div>
  );
}


function MetricLineChart({
  title, subtitle, series, yLabel, locale = "en",
}: {
  title: string;
  subtitle: string;
  yLabel: string;
  locale?: "en" | "fa";
  series: { label: string; values: { x: number; y: number; lower?: number | null; upper?: number | null }[] }[];
}) {
  const width = 760;
  const height = 270;
  const left = 64;
  const right = 18;
  const top = 18;
  const bottom = 42;
  const values = series.flatMap(item => item.values.map(point => point.y)).filter(Number.isFinite);
  const xValues = series.flatMap(item => item.values.map(point => point.x)).filter(Number.isFinite);
  if (!values.length || !xValues.length) {
    return <div className="analytics-chart panel"><h3>{title}</h3><p>{subtitle}</p><div className="plot-empty">{tr("No data available for this chart.", locale)}</div></div>;
  }
  let minY = Math.min(...values);
  let maxY = Math.max(...values);
  if (minY === maxY) { minY -= 0.05; maxY += 0.05; }
  const minX = Math.min(...xValues);
  const maxX = Math.max(...xValues);
  const plotWidth = width - left - right;
  const plotHeight = height - top - bottom;
  const xScale = (value: number) => left + ((value - minX) / Math.max(1, maxX - minX)) * plotWidth;
  const yScale = (value: number) => top + (1 - (value - minY) / (maxY - minY)) * plotHeight;
  const colors = ["#68d9c8", "#f0b46f", "#b89be8", "#79a9ef", "#e38e9b", "#9bc77c"];
  const yTicks = Array.from({ length: 5 }, (_, index) => minY + ((maxY - minY) * index) / 4);
  return (
    <div className="analytics-chart panel">
      <div className="analytics-chart-heading"><div><h3>{title}</h3><p>{subtitle}</p></div><span>{yLabel}</span></div>
      <svg viewBox={`0 0 ${width} ${height}`} role="img" aria-label={title}>
        {yTicks.map((tick, index) => {
          const y = yScale(tick);
          return <g key={index}>
            <line x1={left} y1={y} x2={width-right} y2={y} stroke="#24394b" strokeDasharray="3 5"/>
            <text x={left-9} y={y+4} fill="#8199aa" fontSize="10" textAnchor="end">{fmt(tick, 3)}</text>
          </g>;
        })}
        <line x1={left} y1={top} x2={left} y2={height-bottom} stroke="#607d90"/>
        <line x1={left} y1={height-bottom} x2={width-right} y2={height-bottom} stroke="#607d90"/>
        <text x={left} y={height-12} fill="#8199aa" fontSize="10">NFE {fmt(minX,0)}</text>
        <text x={width-right} y={height-12} fill="#8199aa" fontSize="10" textAnchor="end">{fmt(maxX,0)}</text>
        {series.map((item, index) => {
          const points = item.values.map(point => `${xScale(point.x)},${yScale(point.y)}`).join(" ");
          const upper = item.values.filter(point => point.upper != null);
          const lower = item.values.filter(point => point.lower != null);
          const bandPoints = upper.length === item.values.length && lower.length === item.values.length
            ? [
                ...item.values.map(point => `${xScale(point.x)},${yScale(point.upper as number)}`),
                ...[...item.values].reverse().map(point => `${xScale(point.x)},${yScale(point.lower as number)}`),
              ].join(" ")
            : "";
          return <g key={item.label}>
            {bandPoints && <polygon points={bandPoints} fill={colors[index % colors.length]} opacity=".13"/>}
            <polyline points={points} fill="none"
              stroke={colors[index % colors.length]} strokeWidth="2.3"
              strokeLinecap="round" strokeLinejoin="round"/>
          </g>;
        })}
      </svg>
      <div className="analytics-chart-legend">
        {series.map((item,index) => <span key={item.label}><i style={{background:colors[index % colors.length]}}/>{item.label}</span>)}
      </div>
    </div>
  );
}

export default function App() {
  const [meta, setMeta] = useState<Meta>({ name: "MORP", author: "sia9r", version: "1.0.0" });
  const [status, setStatus] = useState("Connecting");
  const [view, setView] = useState<View>("Overview");
  const [theme, setTheme] = useState<"dark" | "light">(() => {
    try { return window.localStorage.getItem("morp-theme") === "light" ? "light" : "dark"; }
    catch { return "dark"; }
  });
  const [locale, setLocale] = useState<"en" | "fa">(() => {
    try { return window.localStorage.getItem("morp-locale") === "fa" ? "fa" : "en"; }
    catch { return "en"; }
  });
  const [mobileNavOpen, setMobileNavOpen] = useState(false);
  const [commandOpen, setCommandOpen] = useState(false);
  const [commandQuery, setCommandQuery] = useState("");
  const [algorithms, setAlgorithms] = useState<Algorithm[]>([]);
  const [benchmarks, setBenchmarks] = useState<Benchmark[]>([]);
  const [benchmarkSuites, setBenchmarkSuites] = useState<BenchmarkSuite[]>([]);
  const [selectedSuites, setSelectedSuites] = useState<string[]>(["classical", ...DEFAULT_CEC_YEARS.map(year => `cec-${year}`)]);
  const [benchmarkTagDefinitions, setBenchmarkTagDefinitions] = useState<BenchmarkTagDefinition[]>([]);
  const [benchmarkTagFilters, setBenchmarkTagFilters] = useState<string[]>([]);
  const [benchmarkTrackFilters, setBenchmarkTrackFilters] = useState<string[]>([]);
  const [functionIdFilter, setFunctionIdFilter] = useState("");
  const [catalogLoading, setCatalogLoading] = useState(false);
  const [catalogError, setCatalogError] = useState("");
  const [catalogNotice, setCatalogNotice] = useState("");
  const [catalogInitialized, setCatalogInitialized] = useState(false);

  const [selectedAlgorithms, setSelectedAlgorithms] = useState<string[]>([]);
  const [selectedBenchmarks, setSelectedBenchmarks] = useState<string[]>([]);
  const [dimension, setDimension] = useState(30);
  const [experimentDimensions, setExperimentDimensions] = useState("30");
  const [experimentParameterDraft, setExperimentParameterDraft] = useState<Record<string, Record<string, number | boolean | string>>>({});
  const [experimentPlan, setExperimentPlan] = useState<ExperimentPlan | null>(null);
  const [planLoading, setPlanLoading] = useState(false);
  const [runs, setRuns] = useState(3);
  const [maxEvals, setMaxEvals] = useState(15000);
  const [populationSize, setPopulationSize] = useState(30);
  const [seed, setSeed] = useState(2026);
  const [experimentName, setExperimentName] = useState("baseline_comparison");
  const [successTolerance, setSuccessTolerance] = useState("1e-8");
  const [job, setJob] = useState<Job | null>(null);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");
  const [explorerName, setExplorerName] = useState("Sphere");
  const [compareFunctions, setCompareFunctions] = useState<string[]>([]);
  const [explorerSearch, setExplorerSearch] = useState("");
  const [plotResolution, setPlotResolution] = useState(31);
  const [surfaceData, setSurfaceData] = useState<Record<string, SurfaceData>>({});
  const [surfaceLoading, setSurfaceLoading] = useState(false);
  const [surfaceError, setSurfaceError] = useState("");
  const [selectedAlgorithmId, setSelectedAlgorithmId] = useState("PSO");
  const [algorithmSearch, setAlgorithmSearch] = useState("");
  const [algorithmDraft, setAlgorithmDraft] = useState<Record<string, number | boolean | string>>({});
  const [profileName, setProfileName] = useState("PSO Custom Profile");
  const [profileSaving, setProfileSaving] = useState(false);
  const [profileMessage, setProfileMessage] = useState("");
  const [profileError, setProfileError] = useState("");
  const [analyticsJobs, setAnalyticsJobs] = useState<Job[]>([]);
  const [analyticsArchiveLoaded, setAnalyticsArchiveLoaded] = useState(false);
  const [selectedAnalyticsJobId, setSelectedAnalyticsJobId] = useState("");
  const [analyticsData, setAnalyticsData] = useState<AnalyticsPayload | null>(null);
  const [analyticsBenchmark, setAnalyticsBenchmark] = useState("");
  const [analyticsLoading, setAnalyticsLoading] = useState(false);
  const [analyticsError, setAnalyticsError] = useState("");
  const [projectProvenance, setProjectProvenance] = useState<ProjectProvenance | null>(null);
  const [provenanceJobs, setProvenanceJobs] = useState<ProvenanceJobRow[]>([]);
  const [provenanceLoading, setProvenanceLoading] = useState(false);
  const [provenanceError, setProvenanceError] = useState("");
  const [provenanceRefresh, setProvenanceRefresh] = useState(0);
  const [reportRows, setReportRows] = useState<ReportJobRow[]>([]);
  const [reportsLoading, setReportsLoading] = useState(false);
  const [reportBusyId, setReportBusyId] = useState("");
  const [reportError, setReportError] = useState("");
  const [reportNotice, setReportNotice] = useState("");
  const [reportVerification, setReportVerification] = useState<Record<string, ReportVerification>>({});
  const [workflowPresets, setWorkflowPresets] = useState<WorkflowPreset[]>([]);
  const [workflowName, setWorkflowName] = useState("Baseline comparison");
  const [workflowDescription, setWorkflowDescription] = useState("");
  const [workflowTags, setWorkflowTags] = useState("baseline, comparison");
  const [workflowBusy, setWorkflowBusy] = useState(false);
  const [workflowError, setWorkflowError] = useState("");
  const [workflowNotice, setWorkflowNotice] = useState("");
  const [pluginRecords, setPluginRecords] = useState<PluginRecord[]>([]);
  const [pluginSuites, setPluginSuites] = useState<PluginSuiteRecord[]>([]);
  const [pluginLoading, setPluginLoading] = useState(false);
  const [pluginBusyId, setPluginBusyId] = useState("");
  const [pluginError, setPluginError] = useState("");
  const [pluginNotice, setPluginNotice] = useState("");

  useEffect(() => {
    try {
      window.localStorage.setItem("morp-theme", theme);
      window.localStorage.setItem("morp-locale", locale);
    } catch { /* Preferences remain usable for the current session when storage is unavailable. */ }
    document.documentElement.lang = locale;
    document.documentElement.dir = locale === "fa" ? "rtl" : "ltr";
  }, [theme, locale]);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setCommandQuery("");
        setCommandOpen(true);
      }
      if (event.key === "Escape") {
        setCommandOpen(false);
        setMobileNavOpen(false);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const [engineeringProblems, setEngineeringProblems] = useState<EngineeringProblemInfo[]>([]);
  const [engineeringSelectedId, setEngineeringSelectedId] = useState("welded_beam");
  const [engineeringAlgorithm, setEngineeringAlgorithm] = useState("PSO");
  const [engineeringSeed, setEngineeringSeed] = useState(2026);
  const [engineeringMaxEvals, setEngineeringMaxEvals] = useState(5000);
  const [engineeringPopulation, setEngineeringPopulation] = useState(40);
  const [engineeringPenaltyMethod, setEngineeringPenaltyMethod] = useState("adaptive");
  const [engineeringPenaltyFactor, setEngineeringPenaltyFactor] = useState(1000);
  const [engineeringMode, setEngineeringMode] = useState<"single" | "pareto">("single");
  const [engineeringResult, setEngineeringResult] = useState<EngineeringResult | null>(null);
  const [engineeringBusy, setEngineeringBusy] = useState(false);
  const [engineeringError, setEngineeringError] = useState("");
  const [engineeringNotice, setEngineeringNotice] = useState("");
  const [engineeringCustomJson, setEngineeringCustomJson] = useState(
    JSON.stringify({
      name: "My Beam Design",
      category: "custom structural design",
      summary: "A user-defined beam sizing problem.",
      variables: [
        { name: "width", lower: 1, upper: 10, unit: "mm" },
        { name: "height", lower: 1, upper: 20, unit: "mm" }
      ],
      objective: "width * height",
      constraints: [
        { name: "minimum_area", expression: "25 - width * height", sense: "le", scale: 25 }
      ]
    }, null, 2)
  );
  const [engineeringCustomBusy, setEngineeringCustomBusy] = useState(false);


  const [researchStudyType, setResearchStudyType] = useState<ResearchStudyType>("sensitivity");
  const [researchAlgorithm, setResearchAlgorithm] = useState("PSO");
  const [researchBenchmark, setResearchBenchmark] = useState("Sphere");
  const [researchDimension, setResearchDimension] = useState(30);
  const [researchMaxEvals, setResearchMaxEvals] = useState(5000);
  const [researchPopulation, setResearchPopulation] = useState(30);
  const [researchRuns, setResearchRuns] = useState(5);
  const [researchSeed, setResearchSeed] = useState(2026);
  const [researchWorkers, setResearchWorkers] = useState(2);
  const [researchSpecJson, setResearchSpecJson] = useState(researchSpecTemplates.sensitivity);
  const [researchBusy, setResearchBusy] = useState(false);
  const [researchError, setResearchError] = useState("");
  const [researchResult, setResearchResult] = useState<ResearchStudyResult | null>(null);
  const [researchStudyId, setResearchStudyId] = useState("");
  const [researchResumeId, setResearchResumeId] = useState("");


  const [ablationName, setAblationName] = useState("pso_component_ablation");
  const [ablationBenchmarks, setAblationBenchmarks] = useState<string[]>([]);
  const [ablationProfileId, setAblationProfileId] = useState("");
  const [ablationRuns, setAblationRuns] = useState(5);
  const [ablationDimension, setAblationDimension] = useState(30);
  const [ablationMaxEvals, setAblationMaxEvals] = useState(15000);
  const [ablationPopulationSize, setAblationPopulationSize] = useState(30);
  const [ablationSeed, setAblationSeed] = useState(2026);
  const [ablationInertiaStart, setAblationInertiaStart] = useState(0.9);
  const [ablationInertiaEnd, setAblationInertiaEnd] = useState(0.4);
  const [ablationCognitive, setAblationCognitive] = useState(2.0);
  const [ablationSocial, setAblationSocial] = useState(2.0);
  const [ablationStarting, setAblationStarting] = useState(false);
  const [ablationError, setAblationError] = useState("");

  const dimensionTokens = experimentDimensions.split(",").map(value => value.trim());
  const selectedDimensions = [...new Set(dimensionTokens.filter(Boolean).map(Number))];
  const dimensionsValid = dimensionTokens.length > 0
    && dimensionTokens.every(value => /^\d+$/.test(value) && Number(value) >= 2 && Number(value) <= 10000)
    && selectedDimensions.length === dimensionTokens.length
    && selectedDimensions.length <= 20;
  const selectedRunCount = dimensionsValid
    ? selectedAlgorithms.length * selectedBenchmarks.length * selectedDimensions.length * runs
    : 0;
  const isActive = job?.status === "queued" || job?.status === "running";

  useEffect(() => {
    let alive = true;
    Promise.all([
      api<Meta>("/meta"),
      api<{ status: string; version: string }>("/health"),
      api<Algorithm[]>("/algorithms"),
      api<Job[]>("/experiments/jobs?limit=10"),
    ]).then(([m, health, a, recentJobs]) => {
      if (!alive) return;
      setMeta(m); setStatus(health.status === "ok" ? "API connected" : "API unavailable");
      setAlgorithms(a);
      const initialAlgorithmIds = ["RandomSearch", "PSO", "DE"].filter(id => a.some(item => item.id === id));
      setSelectedAlgorithms(initialAlgorithmIds);
      if (a.length > 0) setSelectedAlgorithmId(a.find(x => x.id === "PSO")?.id || a[0].id);
      if (recentJobs.length > 0) setJob(recentJobs[0]);
    }).catch((e: Error) => {
      if (alive) { setStatus("API offline"); setError(e.message); }
    });
    return () => { alive = false; };
  }, []);

  useEffect(() => {
    if (view !== "Workflows") return;
    let alive = true;
    setWorkflowError("");
    api<WorkflowPreset[]>("/experiments/presets")
      .then(items => { if (alive) setWorkflowPresets(items); })
      .catch(error => { if (alive) setWorkflowError(error instanceof Error ? error.message : "Could not load workflow library"); });
    return () => { alive = false; };
  }, [view]);

  useEffect(() => {
    if (view !== "Plugins") return;
    let alive = true;
    setPluginLoading(true);
    setPluginError("");
    api<PluginManagerResponse>("/plugins")
      .then(payload => { if (alive) { setPluginRecords(payload.plugins || []); setPluginSuites(payload.benchmark_suites || []); } })
      .catch(error => { if (alive) setPluginError(error instanceof Error ? error.message : "Could not load plugin inventory"); })
      .finally(() => { if (alive) setPluginLoading(false); });
    return () => { alive = false; };
  }, [view]);

  const refreshPlugins = async () => {
    setPluginLoading(true);
    setPluginError("");
    try {
      const payload = await api<PluginManagerResponse>("/plugins");
      setPluginRecords(payload.plugins || []);
      setPluginSuites(payload.benchmark_suites || []);
    } catch (error) {
      setPluginError(error instanceof Error ? error.message : "Could not load plugin inventory");
    } finally {
      setPluginLoading(false);
    }
  };

  const setPluginActivation = async (plugin: PluginRecord) => {
    setPluginBusyId(plugin.id);
    setPluginError("");
    setPluginNotice("");
    try {
      const result = await api<{ plugin: PluginRecord; note: string }>("/plugins/state", {
        method: "POST",
        body: JSON.stringify({ group: plugin.kind, name: plugin.name, enabled: !plugin.enabled }),
      });
      setPluginRecords(current => current.map(item => item.id === plugin.id ? result.plugin : item));
      setPluginNotice(`${plugin.name}: ${result.plugin.enabled ? "enabled" : "disabled"}. ${result.note}`);
      await refreshCatalog();
    } catch (error) {
      setPluginError(error instanceof Error ? error.message : "Could not update plugin state");
    } finally {
      setPluginBusyId("");
    }
  };

  useEffect(() => {
    let alive = true;
    const loadCatalog = async () => {
      setCatalogLoading(true);
      setCatalogError("");
      setCatalogNotice("");
      try {
        const [base, suites, tagCatalog] = await Promise.all([
          api<Benchmark[]>(`/benchmarks?dimension=${dimension}&include_cec=false`),
          api<BenchmarkSuite[]>(`/benchmarks/suites?dimension=${dimension}`),
          api<{ tags: BenchmarkTagDefinition[] }>(`/metadata/tags?entity_type=benchmark&dimension=${dimension}`),
        ]);
        if (!alive) return;
        const selectedYears = selectedSuites
          .map(id => /^cec-(\d{4})$/.exec(id)?.[1])
          .filter((year): year is string => Boolean(year))
          .map(Number);
        let cecFunctions: Benchmark[] = [];
        if (selectedYears.length) {
          const params = new URLSearchParams({ dimension: String(dimension) });
          selectedYears.forEach(year => params.append("year", String(year)));
          const cec = await api<CecCatalog>(`/cec/catalog?${params.toString()}`);
          if (!alive) return;
          cecFunctions = cec.functions;
          const providerErrors = cec.diagnostics.filter(item => ["error", "incompatible"].includes(item.status));
          const coverageNotices = cec.diagnostics.filter(item => ["partial", "no_compatible_functions"].includes(item.status));
          if (!cec.provider.available) {
            setCatalogError('Bundled CEC provider could not be imported. Verify that the complete MORP archive includes the vendor/opfunu directory.');
          } else if (providerErrors.length) {
            setCatalogError(providerErrors.map(item => `${item.suite}: ${item.status} (${item.message || "provider error"})`).join(" · "));
          }
          if (coverageNotices.length) {
            setCatalogNotice(coverageNotices.map(item => item.status === "partial"
              ? `${item.suite}: ${item.function_count} loaded, ${item.skipped_count || 0} skipped for this dimension.`
              : `${item.suite}: no_compatible_functions (${item.message || `${item.discovered_count || 0} functions discovered`})`).join(" · "));
          }
        }
        const all = [...base, ...cecFunctions];
        const selected = all.filter(item => selectedSuites.includes(item.suite_id || "") || selectedSuites.includes(item.suite));
        setBenchmarkSuites(suites);
        setBenchmarkTagDefinitions(tagCatalog.tags);
        setBenchmarks(selected);
        setSelectedBenchmarks(current => {
          const retained = current.filter(name => selected.some(item => item.name === name));
          if (!catalogInitialized) {
            const defaults = ["Sphere", "Rosenbrock", "Rastrigin", "Ackley", "Griewank"]
              .filter(name => selected.some(item => item.name === name));
            return defaults;
          }
          return retained;
        });
        setAblationBenchmarks(current => {
          const retained = current.filter(name => selected.some(item => item.name === name));
          if (!catalogInitialized) return ["Sphere", "Rosenbrock", "Rastrigin", "Ackley", "Griewank"]
            .filter(name => selected.some(item => item.name === name));
          return retained;
        });
        setCompareFunctions(current => current.filter(name => selected.some(item => item.name === name)));
        if (!selected.some(item => item.name === explorerName)) {
          setExplorerName(selected[0]?.name || "");
        }
        setCatalogInitialized(true);
      } catch (error) {
        if (alive) setCatalogError(error instanceof Error ? error.message : "Could not load benchmark catalog");
      } finally {
        if (alive) setCatalogLoading(false);
      }
    };
    void loadCatalog();
    return () => { alive = false; };
  }, [dimension, selectedSuites]);

  useEffect(() => {
    if (view !== "Analytics") return;
    let alive = true;
    setAnalyticsArchiveLoaded(false);
    api<Job[]>("/experiments/jobs?limit=100")
      .then(items => {
        if (!alive) return;
        const completed = items.filter(item => item.status === "completed");
        setAnalyticsJobs(completed);
        if (!selectedAnalyticsJobId || !completed.some(item => item.job_id === selectedAnalyticsJobId)) {
          setSelectedAnalyticsJobId(completed[0]?.job_id || "");
        }
      })
      .catch((e: Error) => { if (alive) setAnalyticsError(e.message); })
      .finally(() => { if (alive) setAnalyticsArchiveLoaded(true); });
    return () => { alive = false; };
  }, [view]);

  useEffect(() => {
    if (view !== "Analytics" || !selectedAnalyticsJobId) return;
    let alive = true;
    setAnalyticsLoading(true);
    setAnalyticsError("");
    api<AnalyticsPayload>(`/analytics/jobs/${selectedAnalyticsJobId}`)
      .then(data => {
        if (!alive) return;
        setAnalyticsData(data);
        setAnalyticsBenchmark(current => data.benchmarks.includes(current) ? current : (data.benchmarks[0] || ""));
      })
      .catch((e: Error) => { if (alive) setAnalyticsError(e.message); })
      .finally(() => { if (alive) setAnalyticsLoading(false); });
    return () => { alive = false; };
  }, [view, selectedAnalyticsJobId]);

  useEffect(() => {
    if (view !== "Reports") return;
    let alive = true;
    setReportsLoading(true);
    setReportError("");
    api<ReportJobRow[]>("/reports/jobs?limit=50")
      .then(rows => {
        if (alive) setReportRows(rows);
      })
      .catch((error: Error) => {
        if (alive) setReportError(error.message || "Could not load report archive");
      })
      .finally(() => {
        if (alive) setReportsLoading(false);
      });
    return () => { alive = false; };
  }, [view]);

  useEffect(() => {
    if (view !== "Provenance") return;
    let alive = true;
    setProvenanceLoading(true);
    setProvenanceError("");
    Promise.all([
      api<ProjectProvenance>("/provenance/project"),
      api<Job[]>("/experiments/jobs?limit=100"),
    ]).then(async ([projectSnapshot, jobs]) => {
      const completed = jobs.filter(item => item.status === "completed").slice(0, 30);
      const rows = await Promise.all(completed.map(async item => {
        try {
          const verification = await api<ProvenanceVerification>(`/provenance/jobs/${item.job_id}`);
          return { job: item, verification };
        } catch (error) {
          return {
            job: item,
            verification: {
              status: "verification_unavailable",
              integrity_valid: false,
              manifest_present: false,
              files_checked: 0,
              changed_files: [],
              missing_files: [],
              unexpected_files: [],
              merkle_root: null,
              signature_present: false,
              signature_valid: null,
              identity_trusted: null,
              message: error instanceof Error ? error.message : "Verification unavailable",
            } as ProvenanceVerification,
          };
        }
      }));
      if (!alive) return;
      setProjectProvenance(projectSnapshot);
      setProvenanceJobs(rows);
    }).catch((error: Error) => {
      if (alive) setProvenanceError(error.message || "Could not load provenance data");
    }).finally(() => {
      if (alive) setProvenanceLoading(false);
    });
    return () => { alive = false; };
  }, [view, provenanceRefresh]);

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


  const surfaceTargets = useMemo(
    () => Array.from(new Set([explorerName, ...compareFunctions].filter(Boolean))),
    [explorerName, compareFunctions],
  );

  useEffect(() => {
    if (view !== "Benchmarks") return;
    let alive = true;
    const missing = surfaceTargets.filter(
      name => surfaceData[name]?.resolution !== plotResolution ||
              surfaceData[name]?.dimension !== dimension,
    );
    if (missing.length === 0) {
      setSurfaceLoading(false);
      return () => { alive = false; };
    }
    setSurfaceLoading(true);
    setSurfaceError("");
    Promise.all(missing.map(async name => {
      const data = await api<SurfaceData>(
        `/benchmarks/${encodeURIComponent(name)}/surface?dimension=${dimension}&resolution=${plotResolution}`,
      );
      return [name, data] as const;
    })).then(entries => {
      if (alive) setSurfaceData(previous => ({ ...previous, ...Object.fromEntries(entries) }));
    }).catch((e: Error) => {
      if (alive) setSurfaceError(e.message || "Could not load benchmark surface");
    }).finally(() => {
      if (alive) setSurfaceLoading(false);
    });
    return () => { alive = false; };
  }, [view, surfaceTargets, plotResolution, dimension, surfaceData]);


  useEffect(() => {
    if (view !== "Engineering") return;
    let alive = true;
    setEngineeringError("");
    api<EngineeringProblemInfo[]>("/engineering/problems")
      .then(items => {
        if (!alive) return;
        setEngineeringProblems(items);
        if (!items.some(item => item.id === engineeringSelectedId) && items.length) {
          setEngineeringSelectedId(items[0].id);
        }
      })
      .catch((error: Error) => {
        if (alive) setEngineeringError(error.message || "Could not load engineering catalog");
      });
    return () => { alive = false; };
  }, [view]);

  const nav = [
    ["Overview", LayoutDashboard], ["Experiments", FlaskConical], ["Workflows", Workflow], ["Plugins", Plug],
    ["Algorithms", BrainCircuit], ["Algorithm Studio", Code2], ["Benchmarks", Boxes], ["Engineering", Wrench], ["Research Lab", Microscope], ["Statistics", Sigma],
    ["Analytics", LineChart], ["Ablation", GitCompare], ["Reports", FileText], ["Research Operations", Activity], ["Provenance", ShieldCheck],
  ] as const;
  const navItems: WorkspaceNavItem[] = nav.map(([id, icon]) => ({
    id, icon, label: locale === "fa" ? viewLabelsFa[id] : id,
    live: id === "Experiments" && job?.status === "running",
  }));
  const goToView = (nextView: View) => {
    setView(nextView);
    setMobileNavOpen(false);
    setCommandOpen(false);
    setCommandQuery("");
  };

  const toggle = (value: string, selected: string[], setter: (v: string[]) => void) => {
    setExperimentPlan(null);
    setter(selected.includes(value) ? selected.filter(x => x !== value) : [...selected, value]);
  };

  const buildExperimentPayload = () => {
    const algorithmParameters: Record<string, Record<string, number | boolean | string>> = {};
    selectedAlgorithms.forEach(id => {
      const selected = algorithms.find(item => item.id === id);
      if (!selected?.parameters?.length) return;
      const values: Record<string, number | boolean | string> = {};
      selected.parameters.forEach(parameter => {
        values[parameter.key] = parameter.key === "population_size"
          ? populationSize
          : experimentParameterDraft[id]?.[parameter.key] ?? parameter.value ?? parameter.default;
      });
      algorithmParameters[id] = values;
    });
    return {
      algorithms: selectedAlgorithms,
      benchmarks: selectedBenchmarks,
      dimension: selectedDimensions[0] || dimension,
      dimensions: selectedDimensions,
      algorithm_parameters: algorithmParameters,
      runs, max_evals: maxEvals, population_size: populationSize,
      seed, experiment_name: experimentName,
      success_tolerance: Number(successTolerance),
    };
  };

  const saveCurrentWorkflow = async () => {
    setWorkflowBusy(true);
    setWorkflowError("");
    setWorkflowNotice("");
    try {
      if (!dimensionsValid) throw new Error("Enter valid unique dimensions before saving this workflow.");
      if (!selectedAlgorithms.length || !selectedBenchmarks.length) {
        throw new Error("Select at least one algorithm and one benchmark in Experiment Studio first.");
      }
      const config = buildExperimentPayload();
      const created = await api<WorkflowPreset>("/experiments/presets", {
        method: "POST",
        body: JSON.stringify({
          name: workflowName.trim() || experimentName,
          description: workflowDescription,
          tags: workflowTags.split(",").map(tag => tag.trim()).filter(Boolean),
          config,
        }),
      });
      setWorkflowPresets(current => [created, ...current.filter(item => item.id !== created.id)]);
      setWorkflowName(created.name);
      setWorkflowNotice(`Saved “${created.name}” to the local workflow library.`);
    } catch (error) {
      setWorkflowError(error instanceof Error ? error.message : "Could not save workflow");
    } finally {
      setWorkflowBusy(false);
    }
  };

  const loadWorkflow = (preset: WorkflowPreset) => {
    const config = preset.config;
    setSelectedAlgorithms(config.algorithms || []);
    setSelectedBenchmarks(config.benchmarks || []);
    setDimension(config.dimension || config.dimensions?.[0] || 30);
    setExperimentDimensions((config.dimensions || [config.dimension || 30]).join(", "));
    setExperimentParameterDraft(config.algorithm_parameters || {});
    setRuns(config.runs || 3);
    setMaxEvals(config.max_evals || 15000);
    setPopulationSize(config.population_size || 30);
    setSeed(config.seed ?? 2026);
    setExperimentName(config.experiment_name || preset.name.replace(/[^A-Za-z0-9_-]+/g, "_").slice(0, 64));
    setSuccessTolerance(String(config.success_tolerance ?? 1e-8));
    setExperimentPlan(null);
    setError("");
    setView("Experiments");
  };

  const deleteWorkflow = async (presetId: string) => {
    setWorkflowBusy(true);
    setWorkflowError("");
    setWorkflowNotice("");
    try {
      await api<void>(`/experiments/presets/${presetId}`, { method: "DELETE" });
      setWorkflowPresets(current => current.filter(item => item.id !== presetId));
      setWorkflowNotice("Workflow deleted from the local library.");
    } catch (error) {
      setWorkflowError(error instanceof Error ? error.message : "Could not delete workflow");
    } finally {
      setWorkflowBusy(false);
    }
  };

  const previewExperiment = async () => {
    setError(""); setPlanLoading(true);
    try {
      if (!dimensionsValid) throw new Error("Enter up to 20 unique dimensions between 2 and 10000, separated by commas.");
      const plan = await api<ExperimentPlan>("/experiments/plan", {
        method: "POST", body: JSON.stringify(buildExperimentPayload()),
      });
      setExperimentPlan(plan);
      if (!plan.is_valid) setError(plan.issues.flatMap(item => item.reasons).slice(0, 3).join(" "));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not validate the experiment matrix");
      setExperimentPlan(null);
    } finally { setPlanLoading(false); }
  };

  const startExperiment = async () => {
    setError(""); setStarting(true);
    try {
      if (!dimensionsValid) throw new Error("Enter up to 20 unique dimensions between 2 and 10000, separated by commas.");
      const payload = buildExperimentPayload();
      const plan = await api<ExperimentPlan>("/experiments/plan", {
        method: "POST", body: JSON.stringify(payload),
      });
      setExperimentPlan(plan);
      if (!plan.is_valid) {
        const detail = plan.issues.flatMap(item => item.reasons).slice(0, 4).join(" ");
        throw new Error(detail || "The experiment matrix is not compatible.");
      }
      const created = await api<Job>("/experiments/jobs", {
        method: "POST", body: JSON.stringify(payload),
      });
      setJob(created); setView("Experiments");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Experiment could not be started");
    } finally { setStarting(false); }
  };



  const runResearchStudy = async () => {
    setResearchBusy(true);
    setResearchError("");
    setResearchResult(null);
    setResearchStudyId("");
    try {
      const specification = JSON.parse(researchSpecJson);
      if (!specification || Array.isArray(specification) || typeof specification !== "object") {
        throw new Error("Study specification must be a JSON object.");
      }
      const studyId = crypto.randomUUID().replace(/-/g, "").slice(0, 12);
      setResearchStudyId(studyId);
      setResearchResumeId(studyId);
      const payload = {
        study_id: studyId,
        study_type: researchStudyType,
        algorithm: researchAlgorithm,
        benchmark: researchBenchmark,
        dimension: researchDimension,
        max_evals: researchMaxEvals,
        population_size: researchPopulation,
        runs: researchRuns,
        seed: researchSeed,
        workers: researchWorkers,
        confidence: 0.95,
        ...specification,
      };
      const response = await api<ResearchStudyResponse>("/research/studies", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setResearchResult(response.result);
      setResearchStudyId(response.study_id);
      setResearchResumeId(response.study_id);
    } catch (error) {
      setResearchError(error instanceof Error ? error.message : "Research study failed");
    } finally {
      setResearchBusy(false);
    }
  };

  const resumeResearchStudy = async () => {
    if (!/^[a-f0-9]{12}$/.test(researchResumeId)) {
      setResearchError("Enter a valid 12-character study ID.");
      return;
    }
    setResearchBusy(true);
    setResearchError("");
    try {
      const response = await api<ResearchStudyResponse>(`/research/studies/${researchResumeId}/resume`, {
        method: "POST",
      });
      setResearchResult(response.result);
      setResearchStudyId(response.study_id);
    } catch (error) {
      setResearchError(error instanceof Error ? error.message : "Could not resume research study");
    } finally {
      setResearchBusy(false);
    }
  };

  const runEngineering = async () => {
    setEngineeringBusy(true);
    setEngineeringError("");
    setEngineeringNotice("");
    setEngineeringResult(null);
    try {
      const path = engineeringMode === "pareto"
        ? "/engineering/multiobjective/run"
        : "/engineering/solve";
      const payload = engineeringMode === "pareto"
        ? {
            problem_id: engineeringSelectedId,
            seed: engineeringSeed,
            max_evals: engineeringMaxEvals,
            population_size: Math.max(4, engineeringPopulation),
          }
        : {
            problem_id: engineeringSelectedId,
            algorithm: engineeringAlgorithm,
            seed: engineeringSeed,
            max_evals: engineeringMaxEvals,
            population_size: engineeringPopulation,
            penalty_method: engineeringPenaltyMethod,
            penalty_factor: engineeringPenaltyFactor,
          };
      const result = await api<EngineeringResult>(path, {
        method: "POST",
        body: JSON.stringify(payload),
      });
      setEngineeringResult(result);
      setEngineeringNotice(`Saved engineering artifact ${result.artifact_id || "successfully"}.`);
    } catch (error) {
      setEngineeringError(error instanceof Error ? error.message : "Engineering run failed");
    } finally {
      setEngineeringBusy(false);
    }
  };

  const createEngineeringCustomProblem = async () => {
    setEngineeringCustomBusy(true);
    setEngineeringError("");
    setEngineeringNotice("");
    try {
      const problem = JSON.parse(engineeringCustomJson);
      const created = await api<EngineeringProblemInfo>("/engineering/custom-problems", {
        method: "POST",
        body: JSON.stringify({ problem }),
      });
      setEngineeringProblems(current => [...current, created]);
      setEngineeringSelectedId(created.id);
      setEngineeringNotice(`Custom problem "${created.name}" was saved to the local project configuration.`);
    } catch (error) {
      setEngineeringError(error instanceof Error ? error.message : "Custom problem JSON is invalid");
    } finally {
      setEngineeringCustomBusy(false);
    }
  };

  const generateResearchReport = async (jobId: string) => {
    setReportBusyId(jobId);
    setReportError("");
    setReportNotice("");
    try {
      const result = await api<ReportGeneration>(`/reports/jobs/${jobId}/generate`, {
        method: "POST",
      });
      setReportRows(current => current.map(row => row.job.job_id === jobId
        ? {
            ...row,
            report_available: true,
            report_id: result.report_id,
            pdf_sha256: result.pdf_sha256,
            integrity_valid: true,
          }
        : row));
      setReportNotice(`Generated ${result.report_id}. The PDF and proof package are ready.`);
    } catch (error) {
      setReportError(error instanceof Error ? error.message : "Report generation failed");
    } finally {
      setReportBusyId("");
    }
  };

  const verifyResearchReport = async (jobId: string) => {
    setReportBusyId(jobId);
    setReportError("");
    try {
      const result = await api<ReportVerification>(`/reports/jobs/${jobId}/verify`);
      setReportVerification(current => ({ ...current, [jobId]: result }));
      setReportRows(current => current.map(row => row.job.job_id === jobId
        ? { ...row, integrity_valid: result.integrity_valid }
        : row));
    } catch (error) {
      setReportError(error instanceof Error ? error.message : "Report verification failed");
    } finally {
      setReportBusyId("");
    }
  };

  const refreshAnalyticsArchive = async () => {
    setAnalyticsError("");
    setAnalyticsLoading(true);
    try {
      const items = await api<Job[]>("/experiments/jobs?limit=100");
      const completed = items.filter(item => item.status === "completed");
      setAnalyticsJobs(completed);
      setAnalyticsArchiveLoaded(true);
      const target = completed.find(item => item.job_id === selectedAnalyticsJobId) || completed[0];
      if (!target) {
        setAnalyticsData(null);
        setSelectedAnalyticsJobId("");
        return;
      }
      setSelectedAnalyticsJobId(target.job_id);
      const data = await api<AnalyticsPayload>(`/analytics/jobs/${target.job_id}`);
      setAnalyticsData(data);
      setAnalyticsBenchmark(current => data.benchmarks.includes(current) ? current : (data.benchmarks[0] || ""));
    } catch (e) {
      setAnalyticsError(e instanceof Error ? e.message : "Could not refresh the analytics archive");
    } finally {
      setAnalyticsLoading(false);
    }
  };

  const startAblation = async () => {
    setAblationError("");
    setAblationStarting(true);
    try {
      const created = await api<Job>("/experiments/ablation", {
        method: "POST",
        body: JSON.stringify({
          experiment_name: ablationName,
          benchmarks: ablationBenchmarks,
          dimension: ablationDimension,
          runs: ablationRuns,
          max_evals: ablationMaxEvals,
          population_size: ablationPopulationSize,
          seed: ablationSeed,
          profile_id: ablationProfileId || null,
          inertia_start: ablationInertiaStart,
          inertia_end: ablationInertiaEnd,
          cognitive: ablationCognitive,
          social: ablationSocial,
        }),
      });
      setJob(created);
    } catch (e) {
      setAblationError(e instanceof Error ? e.message : "Ablation study could not be started");
    } finally {
      setAblationStarting(false);
    }
  };

  const openJobAnalytics = (jobId: string) => {
    setSelectedAnalyticsJobId(jobId);
    setAnalyticsData(null);
    setView("Analytics");
  };

  const persistAlgorithmProfile = async (mode: "create" | "update") => {
    if (!selectedAlgorithm || selectedAlgorithm.base_algorithm === "RandomSearch") return;
    setProfileSaving(true);
    setProfileError("");
    setProfileMessage("");
    try {
      const numericParameters = Object.fromEntries(
        Object.entries(algorithmDraft).filter((entry): entry is [string, number] => typeof entry[1] === "number"),
      );
      const payload = {
        name: profileName,
        base_algorithm: selectedAlgorithm.base_algorithm,
        parameters: numericParameters,
      };
      const saved = mode === "update" && selectedAlgorithm.is_custom
        ? await api<Algorithm>(`/algorithm-profiles/${selectedAlgorithm.id}`, {
            method: "PUT",
            body: JSON.stringify({ name: profileName, parameters: numericParameters }),
          })
        : await api<Algorithm>("/algorithm-profiles", {
            method: "POST",
            body: JSON.stringify(payload),
          });
      const updated = await api<Algorithm[]>("/algorithms");
      setAlgorithms(updated);
      setSelectedAlgorithmId(saved.id);
      setProfileMessage(mode === "update" && selectedAlgorithm.is_custom
        ? "Profile updated and saved locally."
        : "New parameter profile saved locally.");
    } catch (e) {
      setProfileError(e instanceof Error ? e.message : "Could not save profile");
    } finally {
      setProfileSaving(false);
    }
  };

  const deleteAlgorithmProfile = async () => {
    if (!selectedAlgorithm?.is_custom) return;
    if (!window.confirm(`Delete the local profile "${selectedAlgorithm.name}"?`)) return;
    setProfileSaving(true);
    setProfileError("");
    try {
      await api(`/algorithm-profiles/${selectedAlgorithm.id}`, { method: "DELETE" });
      const updated = await api<Algorithm[]>("/algorithms");
      setAlgorithms(updated);
      setSelectedAlgorithms(current => current.filter(id => id !== selectedAlgorithm.id));
      setSelectedAlgorithmId(updated.find(item => item.id === "PSO")?.id || updated[0]?.id || "");
      setProfileMessage("Profile deleted from this local MORP installation.");
    } catch (e) {
      setProfileError(e instanceof Error ? e.message : "Could not delete profile");
    } finally {
      setProfileSaving(false);
    }
  };

  const addAlgorithmToExperiment = () => {
    if (!selectedAlgorithm) return;
    setSelectedAlgorithms(current => current.includes(selectedAlgorithm.id)
      ? current
      : [...current, selectedAlgorithm.id]);
    setView("Experiments");
  };

  const refreshCatalog = async () => {
    setError("");
    try {
      const a = await api<Algorithm[]>("/algorithms");
      setAlgorithms(a);
      // Re-trigger the registry-backed suite/function discovery without hard-coded catalogs.
      setSelectedSuites(current => [...current]);
    } catch (e) { setError(e instanceof Error ? e.message : "Catalog refresh failed"); }
  };

  const groupedSummary = useMemo(() => job?.summary || [], [job?.summary]);
  const selectedAlgorithm = algorithms.find(item => item.id === selectedAlgorithmId);
  const filteredAlgorithms = useMemo(() => {
    const query = algorithmSearch.trim().toLowerCase();
    if (!query) return algorithms;
    return algorithms.filter(item =>
      [item.name, item.display_name || "", item.family, item.description, item.base_algorithm]
        .some(value => value.toLowerCase().includes(query)),
    );
  }, [algorithms, algorithmSearch]);
  useEffect(() => {
    if (!selectedAlgorithm) return;
    setAlgorithmDraft(Object.fromEntries(
      selectedAlgorithm.parameters.map(parameter => [parameter.key, parameter.value]),
    ));
    setProfileName(selectedAlgorithm.is_custom ? selectedAlgorithm.name : `${selectedAlgorithm.base_algorithm} Custom`);
  }, [selectedAlgorithmId, algorithms]);
  const selectedBenchmark = benchmarks.find(item => item.name === explorerName);
  const filteredBenchmarks = useMemo(() => {
    const query = explorerSearch.trim().toLowerCase();
    const functionId = functionIdFilter.trim() ? Number(functionIdFilter) : null;
    return benchmarks.filter(item => {
      if (query && ![item.name, item.description, item.landscape, item.separability, item.suite, item.track || ""]
        .some(value => value.toLowerCase().includes(query))) return false;
      if (benchmarkTagFilters.length && !benchmarkTagFilters.every(tag => (item.tags || []).includes(tag))) return false;
      if (benchmarkTrackFilters.length && !benchmarkTrackFilters.includes(item.track || "")) return false;
      if (functionId !== null && (!Number.isInteger(functionId) || item.function_id !== functionId)) return false;
      return true;
    });
  }, [benchmarks, explorerSearch, functionIdFilter, benchmarkTagFilters, benchmarkTrackFilters]);
  const availableBenchmarkTracks = useMemo(
    () => [...new Set(benchmarks.map(item => item.track).filter((value): value is string => Boolean(value)))].sort(),
    [benchmarks],
  );
  const landscapeTagOptions = benchmarkTagDefinitions.filter(item => item.group === "landscape");
  const separabilityTagOptions = benchmarkTagDefinitions.filter(item => item.group === "separability");
  const selectedAblationProfile = algorithms.find(item => item.id === ablationProfileId);
  const ablationParameterValue = (key: string, fallback: number) => {
    const value = selectedAblationProfile?.parameters.find(parameter => parameter.key === key)?.value;
    return typeof value === "number" ? value : fallback;
  };
  const analyticsCurvesForBenchmark = useMemo(
    () => (analyticsData?.curves || []).filter(curve => curve.benchmark === analyticsBenchmark),
    [analyticsData, analyticsBenchmark],
  );
  const convergenceSeries = analyticsCurvesForBenchmark.map(curve => ({
    label: curve.algorithm,
    values: curve.points.map(point => ({
      x: point.nfe, y: point.mean_best, lower: point.q25_best, upper: point.q75_best,
    })),
  }));
  const diversitySeries = analyticsCurvesForBenchmark.filter(curve => curve.diversity_available).map(curve => ({
    label: curve.algorithm,
    values: curve.points.filter(point => point.mean_diversity !== null)
      .map(point => ({
        x: point.nfe, y: point.mean_diversity as number,
        lower: point.q25_diversity, upper: point.q75_diversity,
      })),
  }));

  const appContent = (
    <div className={`app-shell ${theme === "light" ? "theme-light" : ""} ${mobileNavOpen ? "nav-open" : ""}`} data-theme={theme} dir={locale === "fa" ? "rtl" : "ltr"}>
      {mobileNavOpen && <button className="mobile-nav-backdrop" aria-label="Close navigation" onClick={() => setMobileNavOpen(false)}/>}
      <WorkspaceSidebar navItems={navItems} activePage={view} locale={locale}
        version={meta.version} author={meta.author} onNavigate={goToView}
        onClose={() => setMobileNavOpen(false)}/>

      <main className="main-area">
        <WorkspaceToolbar
          pageLabel={locale === "fa" ? viewLabelsFa[view] : view}
          status={status} theme={theme} locale={locale}
          onToggleTheme={() => setTheme(value => value === "dark" ? "light" : "dark")}
          onToggleLocale={() => setLocale(value => value === "en" ? "fa" : "en")}
          onOpenPalette={() => { setCommandQuery(""); setCommandOpen(true); }}
          onOpenMobileNav={() => setMobileNavOpen(true)}
        />
        <CommandPalette open={commandOpen} query={commandQuery} navItems={navItems}
          locale={locale} onQueryChange={setCommandQuery} onNavigate={goToView}
          onClose={() => setCommandOpen(false)}/>


        {view === "Overview" && <section className="page-content">
          <div className="eyebrow">SCIENTIFIC COMPUTING ENVIRONMENT / V1.0.0</div>
          <div className="page-title-row"><div><h1>{meta.name} <span>Research Platform</span></h1><p className="lead">Design algorithms. Build controlled experiments. Inspect search behavior. Evaluate evidence.</p></div><button className="primary-button" onClick={() => setView("Experiments")}><Play size={16}/> Open Experiment Studio</button></div>
          <OverviewMetrics algorithmCount={algorithms.length} benchmarkCount={benchmarks.length}
            suiteCount={benchmarkSuites.length} job={job} locale={locale}/>
          <div className="hero-panel"><div className="hero-copy"><span className="hero-tag"><Zap size={13}/> EXPERIMENT ANALYTICS IS LIVE</span><h2>From algorithm idea<br/>to <em>reproducible evidence.</em></h2><p>Run controlled experiments, compare convergence and population spread, inspect paired statistical tests, and perform PSO component ablations.</p><button className="hero-link" onClick={() => setView("Experiments")}>Configure an experiment <ChevronRight size={16}/></button></div><div className="hero-visual"><div className="orbit orbit-a"/><div className="orbit orbit-b"/><div className="orbit-core"><Atom size={54}/></div><span className="orbit-node node-a"/><span className="orbit-node node-b"/><span className="orbit-node node-c"/></div></div>
          <div className="section-heading"><div><small>PLATFORM SNAPSHOT</small><h3>Research modules</h3></div><span>Modular · Extensible · Reproducible</span></div>
          <div className="module-grid">
            {[[BrainCircuit,"Algorithm Explorer & Designer","Inspect update rules and create editable parameter profiles"],[Boxes,"Benchmark & CEC Explorer","Select multiple suites, CEC years, tracks and individual functions"],[FlaskConical,"Experiment Studio","Multi-run execution with live NFE progress"],[LineChart,"Experiment Analytics","Aligned convergence, population diversity and rank analysis"],[GitCompare,"Ablation Studio","Controlled PSO component-removal experiments"],[Sigma,"Statistical Lab","Paired Wilcoxon, Holm correction and Friedman analysis"],[ShieldCheck,"Provenance Center","File attribution, artifact fingerprints and integrity verification"]].map(([Icon,title,desc]) => {
              const I = Icon as typeof Activity;
              return <article className="module-card" key={String(title)}><div className="module-icon"><I size={19}/></div><h4>{String(title)}</h4><p>{String(desc)}</p><span>MODULE</span></article>;
            })}
          </div>
          <div className="honesty-note"><CheckCircle2 size={17}/><span>Scientific integrity: CEC suites and engineering problems are not presented as validated or executable until their data, equations, constraints and reference results have been checked.</span></div>
        </section>}

        {view === "Workflows" && <section className="page-content">
          <div className="eyebrow">RESEARCH WORKFLOW / REUSABLE EXPERIMENT DESIGNS</div>
          <div className="page-title-row"><div><h1>Workflow <span>Library</span></h1><p className="lead">Save validated experiment configurations, reuse them later, and keep a consistent protocol across research runs.</p></div><span className="workflow-count">{workflowPresets.length} SAVED WORKFLOWS</span></div>
          <div className="workflow-layout">
            <div className="panel workflow-save-panel">
              <div className="panel-heading"><div><span className="step">01</span><div><h3>Save current experiment design</h3><p>Uses the current selections and settings from Experiment Studio. Saving does not execute an experiment.</p></div></div></div>
              <label className="workflow-field"><span>Workflow name</span><input value={workflowName} maxLength={80} onChange={event => setWorkflowName(event.target.value)} placeholder="e.g. CEC baseline comparison"/></label>
              <label className="workflow-field"><span>Description</span><textarea value={workflowDescription} maxLength={500} onChange={event => setWorkflowDescription(event.target.value)} placeholder="Purpose, hypothesis, or protocol notes" rows={3}/></label>
              <label className="workflow-field"><span>Tags <small>comma-separated, up to 12</small></span><input value={workflowTags} onChange={event => setWorkflowTags(event.target.value)} placeholder="baseline, robustness, cec"/></label>
              <div className="workflow-current-summary"><div><b>{selectedAlgorithms.length}</b><small>algorithms selected</small></div><div><b>{selectedBenchmarks.length}</b><small>functions selected</small></div><div><b>{dimensionsValid ? selectedDimensions.length : 0}</b><small>dimensions selected</small></div><div><b>{selectedRunCount.toLocaleString()}</b><small>planned runs</small></div></div>
              <div className="workflow-actions"><button className="primary-button" onClick={saveCurrentWorkflow} disabled={workflowBusy}>{workflowBusy ? <RefreshCw size={15} className="spin"/> : <Save size={15}/>} Save current design</button><button className="ghost-button" onClick={() => setView("Experiments")}>Open Experiment Studio</button></div>
              {workflowNotice && <div className="success-banner"><CheckCircle2 size={15}/>{workflowNotice}</div>}
              {workflowError && <div className="error-banner">{workflowError}</div>}
            </div>
            <div className="workflow-library-column">
              <div className="section-heading"><div><small>LOCAL PROJECT CONFIGURATION</small><h3>Saved workflows</h3></div><button className="ghost-button" onClick={() => api<WorkflowPreset[]>("/experiments/presets").then(setWorkflowPresets).catch((error: Error) => setWorkflowError(error.message))}><RefreshCw size={14}/> Refresh</button></div>
              {workflowPresets.length === 0 && <div className="panel empty-workflows"><div className="empty-icon"><Workflow size={24}/></div><b>No saved workflows yet</b><p>Configure an experiment in Experiment Studio, then save its design here for reuse.</p></div>}
              <div className="workflow-card-list">{workflowPresets.map(preset => <article className="panel workflow-card" key={preset.id}>
                <div className="workflow-card-top"><div><h3>{preset.name}</h3><p>{preset.description || "No description provided."}</p></div><span className="workflow-schema">SCHEMA {preset.schema_version}</span></div>
                <div className="workflow-tags">{preset.tags.map(tag => <span key={tag}>{tag}</span>)}</div>
                <div className="workflow-card-metrics"><span><b>{preset.config.algorithms.length}</b> algorithms</span><span><b>{preset.config.benchmarks.length}</b> functions</span><span><b>{(preset.config.dimensions || [preset.config.dimension]).length}</b> dimensions</span><span><b>{preset.config.runs}</b> runs/cell</span></div>
                <div className="workflow-card-footer"><small>Updated {new Date(preset.updated_at).toLocaleString()}</small><div><button className="primary-button small-button" onClick={() => loadWorkflow(preset)}><Play size={13}/> Load into Studio</button><button className="danger-ghost-button" disabled={workflowBusy} onClick={() => deleteWorkflow(preset.id)}><Trash2 size={14}/> Delete</button></div></div>
              </article>)}</div>
            </div>
          </div>
          <div className="honesty-note"><ShieldCheck size={16}/> Workflows store JSON configuration only. They do not store executable Python, optimizer code, benchmark source code or result files. A loaded workflow is revalidated against the current registries before execution.</div>
        </section>}

        {view === "Plugins" && <section className="page-content">
          <div className="eyebrow">{locale === "fa" ? "اکوسیستم افزونه‌ها / نقاط اتصال نصب‌شده" : "EXTENSION ECOSYSTEM / INSTALLED ENTRY POINTS"}</div>
          <div className="page-title-row"><div><h1>{locale === "fa" ? <>مدیریت <span>افزونه‌ها</span></> : <>Plugin <span>Manager</span></>}</h1><p className="lead">{locale === "fa" ? "افزونه‌های الگوریتم، بنچمارک و مهندسی نصب‌شده را شناسایی کنید و بارگذاری آن‌ها در Registry را بدون تغییر سورس پروژه فعال یا غیرفعال کنید." : "Discover installed algorithm, benchmark and engineering extensions. Enable or disable their registry loading without changing project source files."}</p></div><button className="ghost-button" onClick={refreshPlugins} disabled={pluginLoading}><RefreshCw size={14} className={pluginLoading ? "spin" : ""}/> {locale === "fa" ? "بازخوانی فهرست" : "Refresh inventory"}</button></div>
          <div className="plugin-manager-summary">
            <article><span>{locale === "fa" ? "افزونه‌های نصب‌شده" : "INSTALLED EXTENSIONS"}</span><b>{pluginRecords.length}</b><small>{locale === "fa" ? "نقاط اتصال شناسایی‌شده" : "Discovered entry points"}</small></article>
            <article><span>{locale === "fa" ? "فعال" : "ENABLED"}</span><b>{pluginRecords.filter(item => item.enabled).length}</b><small>{locale === "fa" ? "مجاز برای بارگذاری در Registry" : "Eligible for registry loading"}</small></article>
            <article><span>{locale === "fa" ? "غیرفعال" : "DISABLED"}</span><b>{pluginRecords.filter(item => !item.enabled).length}</b><small>{locale === "fa" ? "نادیده‌گرفته‌شده توسط Registryها" : "Skipped by MORP registries"}</small></article>
          </div>
          {pluginNotice && <div className="success-banner"><CheckCircle2 size={15}/>{pluginNotice}</div>}
          {pluginError && <div className="error-banner">{pluginError}</div>}
          {pluginRecords.length === 0 && !pluginLoading && <div className="panel empty-workflows"><div className="empty-icon"><Plug size={24}/></div><b>{locale === "fa" ? "افزونه شخص ثالثی شناسایی نشد" : "No third-party plugins discovered"}</b><p>{locale === "fa" ? "یک بسته Python دارای یکی از Entry Pointهای پشتیبانی‌شده MORP نصب کنید و سپس فهرست را بازخوانی کنید." : "Install a Python package that declares one of MORP's supported entry-point groups, then refresh this inventory."}</p></div>}
          <div className="plugin-card-list">{pluginRecords.map(plugin => <article className="panel plugin-card" key={plugin.id}>
            <div className="plugin-card-main"><div className="plugin-icon"><Plug size={18}/></div><div className="plugin-card-copy"><div className="plugin-title-line"><h3>{plugin.name}</h3><span className={`plugin-state ${plugin.enabled ? "enabled" : "disabled"}`}>{locale === "fa" ? (plugin.enabled ? "فعال" : "غیرفعال") : (plugin.enabled ? "ENABLED" : "DISABLED")}</span></div><p>{tr(plugin.summary || plugin.entry_point, locale)}</p><div className="plugin-metadata"><span>{tr(plugin.kind, locale)}</span><span>{plugin.distribution || "Unknown distribution"}{plugin.version ? ` · ${plugin.version}` : ""}</span><span>{plugin.license || "License not declared"}</span></div><small className="plugin-entry-point">{plugin.entry_point_group} → {plugin.entry_point}</small></div></div>
            <div className="plugin-card-actions"><button className={plugin.enabled ? "danger-ghost-button" : "primary-button small-button"} disabled={pluginBusyId === plugin.id} onClick={() => setPluginActivation(plugin)}>{pluginBusyId === plugin.id ? <RefreshCw size={13} className="spin"/> : <Plug size={13}/>} {locale === "fa" ? (plugin.enabled ? "غیرفعال‌سازی" : "فعال‌سازی") : (plugin.enabled ? "Disable" : "Enable")}</button></div>
          </article>)}</div>
          <div className="section-heading plugin-provider-heading"><div><small>{locale === "fa" ? "وضعیت ارائه‌دهنده‌ها" : "PROVIDER AVAILABILITY"}</small><h3>{locale === "fa" ? "مجموعه‌های بنچمارک و CEC" : "Benchmark & CEC Providers"}</h3></div><span className="workflow-count">{pluginSuites.length} {locale === "fa" ? "مجموعه شناسایی‌شده" : "DISCOVERED SUITES"}</span></div>
          <div className="plugin-suite-grid">{pluginSuites.map(suite => <article className="panel plugin-suite-card" key={suite.id}>
            <div className="plugin-suite-top"><b>{suite.name}</b><span className={`plugin-state ${suite.is_executable ? "enabled" : "disabled"}`}>{locale === "fa" ? (suite.is_executable ? "قابل اجرا" : suite.status === "not_installed" ? "نصب نشده" : tr(suite.status, locale)) : (suite.is_executable ? "EXECUTABLE" : suite.status.toUpperCase())}</span></div>
            <div className="plugin-suite-details"><span><b>{suite.function_count}</b> {locale === "fa" ? "تابع" : "functions"}</span><span>{suite.provider}{suite.provider_version ? ` · ${suite.provider_version}` : ""}</span><span>{suite.license_note}</span></div>
            {!suite.is_executable && suite.install_hint && <small className="plugin-install-hint">{suite.install_hint}</small>}
          </article>)}</div>
          <div className="honesty-note"><ShieldCheck size={16}/> {locale === "fa" ? "کشف افزونه فقط فراداده بسته نصب‌شده را می‌خواند. فعال‌سازی یا غیرفعال‌سازی تعیین می‌کند MORP در نوبت بعدی کشف Registry افزونه را وارد کند یا خیر. این مدیر محلی بسته Python نصب یا حذف نمی‌کند، کد دانلود نمی‌کند و ایمنی، اعتبار علمی یا مجوز افزونه را تأیید نمی‌کند. Jobهای در حال اجرا متوقف نمی‌شوند. پیش از فعال‌سازی، بسته و مجوز آن را بررسی کنید." : "Plugin discovery reads installed package metadata. Enabling or disabling controls whether MORP imports the plugin during the next registry discovery. This local manager does not install or remove Python packages, download source code, or certify plugin safety, scientific validity or licensing. Already-running jobs are not interrupted. Review the package and its license before enabling it."}</div>
        </section>}

        {view === "Experiments" && <section className="page-content">
          <div className="eyebrow">RESEARCH WORKFLOW / EXPERIMENT ORCHESTRATION</div>
          <div className="page-title-row"><div><h1>Experiment <span>Studio</span></h1><p className="lead">Build a reproducible experiment matrix and monitor every run.</p></div><button className="ghost-button" onClick={refreshCatalog}><RefreshCw size={15}/> Refresh catalog</button></div>

          <div className="studio-grid">
            <div className="studio-main">
              <div className="panel selection-panel">
                <div className="panel-heading"><div><span className="step">01</span><div><h3>Choose algorithms</h3><p>Select one or more registered optimizers.</p></div></div><div className="selection-actions"><button onClick={() => { setExperimentPlan(null); setSelectedAlgorithms(algorithms.map(x => x.id)); }}>Select all</button><button onClick={() => { setExperimentPlan(null); setSelectedAlgorithms([]); }}>Clear</button></div></div>
                <div className="choice-grid algorithms-grid">{algorithms.map(a => <label key={a.id} className={`choice-card ${selectedAlgorithms.includes(a.id) ? "checked" : ""}`}><input type="checkbox" checked={selectedAlgorithms.includes(a.id)} onChange={() => toggle(a.id, selectedAlgorithms, setSelectedAlgorithms)}/><span className="custom-check"><Check size={12}/></span><span className="choice-copy"><b>{a.display_name || a.name}</b><small>{tr(a.family, locale)} · {tr(a.role, locale)}{a.is_custom ? (locale === "fa" ? " · پروفایل سفارشی" : " · CUSTOM PROFILE") : ""}</small><em>{tr(a.description, locale)}</em></span><BrainCircuit size={17} className="choice-symbol"/></label>)}</div>
              </div>

              <div className="panel selection-panel">
                <div className="panel-heading"><div><span className="step">02</span><div><h3>Choose benchmarks</h3><p>All functions are instantiated at the selected dimension.</p></div></div><div className="selection-actions"><button onClick={() => { setExperimentPlan(null); setSelectedBenchmarks(benchmarks.map(x => x.name)); }}>Select all functions in selected suites</button><button onClick={() => { setExperimentPlan(null); setSelectedBenchmarks([]); }}>Clear</button></div></div>
                <div className="choice-grid benchmark-grid">{benchmarks.map(b => <label key={b.name} className={`choice-card benchmark-choice ${selectedBenchmarks.includes(b.name) ? "checked" : ""}`}><input type="checkbox" checked={selectedBenchmarks.includes(b.name)} onChange={() => toggle(b.name, selectedBenchmarks, setSelectedBenchmarks)}/><span className="custom-check"><Check size={12}/></span><span className="choice-copy"><b>{b.name}</b><small>{tr(b.family, locale)}</small><em>Bounds: [{String(b.lower_bound)}, {String(b.upper_bound)}] · f*: {fmt(b.optimum, 4)}</em></span><Target size={17} className="choice-symbol"/></label>)}</div>
              </div>

              <div className="panel config-panel">
                <div className="panel-heading"><div><span className="step">03</span><div><h3>Experiment protocol</h3><p>Set the computational budget and reproducibility controls.</p></div></div><SlidersHorizontal size={18} className="muted-icon"/></div>
                <div className="form-grid">
                  <label>Experiment name<input value={experimentName} onChange={e => setExperimentName(e.target.value)} maxLength={64} placeholder="baseline_comparison"/></label>
                  <label>Dimensions (comma-separated)<input value={experimentDimensions} onChange={e => {
                    const next = e.target.value;
                    setExperimentDimensions(next);
                    const firstDimension = next.split(",").map(value => Number(value.trim())).find(value => Number.isInteger(value) && value >= 2);
                    if (firstDimension !== undefined) setDimension(firstDimension);
                    setExperimentPlan(null);
                  }} placeholder="10, 30, 50"/><small>The first dimension also controls CEC Explorer availability; CEC 2021/2022 require D=10 or D=20.</small></label>
                  <label>Independent runs<input type="number" min={1} max={1000} value={runs} onChange={e => { setRuns(Math.max(1, Number(e.target.value))); setExperimentPlan(null); }}/></label>
                  <label>Max objective evaluations (NFE)<input type="number" min={1} max={10000000} value={maxEvals} onChange={e => { setMaxEvals(Math.max(1, Number(e.target.value))); setExperimentPlan(null); }}/></label>
                  <label>Population size<input type="number" min={2} max={10000} value={populationSize} onChange={e => { setPopulationSize(Math.max(2, Number(e.target.value))); setExperimentPlan(null); }}/></label>
                  <label>Base random seed<input type="number" value={seed} onChange={e => { setSeed(Number(e.target.value)); setExperimentPlan(null); }}/></label>
                  <label>Absolute success tolerance<input value={successTolerance} onChange={e => { setSuccessTolerance(e.target.value); setExperimentPlan(null); }} placeholder="1e-8"/></label>
                </div>
                <div className="protocol-foot"><CircleDot size={14}/> The same seed sequence is reused for every algorithm within each benchmark and dimension, preserving paired comparisons.</div>
                <div className="protocol-preset-row">
                  <button type="button" className="ghost-button" onClick={() => {
                    setRuns(30);
                    setMaxEvals(15000);
                    setPopulationSize(30);
                    setExperimentPlan(null);
                  }}>Apply PySOA article budget · 30 runs / 15,000 NFE / population 30</button>
                  <small>Article-reported budget for classical, CEC 2019 and CEC 2017 experiments. Set dimensions separately to match each benchmark section; seed 2026 is MORP's reproducibility seed, not a seed reported by the article.</small>
                </div>
              </div>

              {selectedAlgorithms.some(id => (algorithms.find(item => item.id === id)?.parameters.length || 0) > 0) && <div className="panel builder-parameters">
                <div className="panel-heading"><div><span className="step">04</span><div><h3>Algorithm-specific parameters</h3><p>Algorithm hyperparameters are configured per implementation. Population size is synchronized from Experiment protocol; dimension is inherited from each benchmark and applies to every selected algorithm.</p></div></div><SlidersHorizontal size={18} className="muted-icon"/></div>
                <div className="builder-parameter-list">{selectedAlgorithms.map(id => {
                  const selected = algorithms.find(item => item.id === id);
                  if (!selected?.parameters?.length) return null;
                  return <details className="builder-parameter-item" key={id}>
                    <summary><b>{selected.display_name || selected.name}</b><span>{selected.parameters.length} {locale === "fa" ? "پارامتر" : "parameters"} · {tr(selected.family, locale)}</span></summary>
                    <div className="form-grid">{selected.parameters.map(parameter => {
                      const protocolSynced = parameter.key === "population_size";
                      const value = protocolSynced
                        ? populationSize
                        : experimentParameterDraft[id]?.[parameter.key] ?? parameter.value ?? parameter.default;
                      const update = (next: number | boolean | string) => {
                        setExperimentPlan(null);
                        setExperimentParameterDraft(current => ({
                          ...current, [id]: { ...(current[id] || {}), [parameter.key]: next },
                        }));
                      };
                      return <label key={`${id}-${parameter.key}`}>{tr(parameter.label, locale)}
                        {parameter.type === "boolean" ? <input type="checkbox" checked={Boolean(value)} onChange={event => update(event.target.checked)}/>
                          : parameter.type === "select" ? <select value={String(value)} onChange={event => update(parameter.options?.find(option => String(option) === event.target.value) ?? event.target.value)}>
                            {(parameter.options || []).map(option => <option key={String(option)} value={String(option)}>{String(option)}</option>)}
                          </select>
                          : parameter.type === "string" ? <input type="text" value={String(value)} onChange={event => update(event.target.value)}/>
                          : <input type="number" min={parameter.min} max={parameter.max} step={parameter.step || (parameter.type === "integer" ? 1 : 0.01)}
                            value={Number(value)} disabled={protocolSynced}
                            onChange={event => update(event.target.value === "" ? Number(parameter.default) : Number(event.target.value))}/>}
                        <small>{tr(parameter.description, locale)}{protocolSynced ? " · Synced with Experiment protocol → Population size." : ""}</small>
                      </label>;
                    })}</div>
                  </details>;
                })}</div>
              </div>}

              <div className="launch-row"><div><b>{selectedRunCount.toLocaleString()} total runs</b><small>{selectedAlgorithms.length} algorithms × {selectedBenchmarks.length} functions × {selectedDimensions.length} dimensions × {runs} runs</small></div><div className="launch-actions"><button className="ghost-button" disabled={planLoading || !selectedRunCount} onClick={previewExperiment}>{planLoading ? <RefreshCw size={15} className="spin"/> : <ClipboardCheck size={15}/>} Preview matrix</button><button className="primary-button launch-button" disabled={starting || !!isActive || !selectedRunCount || !experimentName.trim()} onClick={startExperiment}>{starting ? <RefreshCw size={16} className="spin"/> : <Play size={16}/>} {starting ? "Starting…" : isActive ? "Experiment running" : "Launch experiment"}</button></div></div>
              {experimentPlan && <div className="panel matrix-preview"><div className="section-heading results-heading"><div><small>SERVER-VALIDATED EXPERIMENT DESIGN</small><h3>Experiment matrix</h3></div><span className={experimentPlan.is_valid ? "plan-valid" : "plan-invalid"}>{experimentPlan.is_valid ? "COMPATIBLE" : "NEEDS ATTENTION"}</span></div>
                <div className="matrix-metrics"><div><b>{experimentPlan.counts.matrix_cells}</b><small>matrix cells</small></div><div><b>{experimentPlan.counts.total_runs.toLocaleString()}</b><small>total runs</small></div><div><b>{experimentPlan.counts.aggregate_nfe_budget.toLocaleString()}</b><small>aggregate NFE budget</small></div><div><b>{experimentPlan.counts.incompatible_cells}</b><small>incompatible cells</small></div></div>
                <div className="matrix-cell-list">{experimentPlan.matrix.slice(0, 12).map((cell, index) => <div className="matrix-cell" key={`${cell.algorithm_id}-${cell.benchmark}-${cell.dimension}-${index}`}><span className={cell.status === "ready" ? "matrix-ready" : "matrix-incompatible"}>{tr(cell.status, locale)}</span><b>{cell.algorithm_id}</b><span>{cell.benchmark}</span><small>D={cell.dimension}</small></div>)}</div>
                {experimentPlan.matrix.length > 12 && <p className="table-note">Showing 12 of {experimentPlan.matrix.length} matrix cells. The complete matrix is returned by the server-side plan response.</p>}
                {experimentPlan.issues.length > 0 && <ul className="matrix-issues">{experimentPlan.issues.slice(0, 5).map((issue, index) => <li key={index}>{issue.reasons.join(" ")}</li>)}</ul>}
                <p className="table-note">{experimentPlan.execution_note}</p>
              </div>}
              {error && <div className="error-banner">{error}</div>}
            </div>

            <aside className="studio-side">
              <div className="panel live-panel">
                <div className="live-panel-top"><div><small>EXECUTION MONITOR</small><h3>Live status</h3></div><span className={`status-pill ${job?.status || "idle"}`}>{job?.status || "idle"}</span></div>
                {!job && <div className="empty-monitor"><div className="empty-icon"><Activity size={25}/></div><b>Ready for execution</b><p>Configure your experiment and launch it. Progress, current NFE and results will appear here.</p></div>}
                {job && <>
                  <div className="progress-number">{fmt(job.progress_percent, 1)}<small>%</small></div>
                  <div className="progress-track"><div className="progress-fill" style={{width: `${Math.min(100, job.progress_percent)}%`}}/></div>
                  <div className="progress-caption"><span>{job.completed_runs} / {job.total_runs} {locale === "fa" ? "اجرا تکمیل شد" : "runs completed"}</span><b>{tr(job.status, locale)}</b></div>
                  <div className="monitor-divider"/>
                  <div className="metric-row"><span>Algorithm</span><b>{job.current_algorithm || "—"}</b></div>
                  <div className="metric-row"><span>Benchmark</span><b>{job.current_function || "—"}</b></div>
                  <div className="metric-row"><span>Dimension</span><b>{job.current_dimension ? `D=${job.current_dimension}` : "—"}</b></div>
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

          {job?.status === "completed" && groupedSummary.length > 0 && <div className="panel results-panel"><div className="section-heading results-heading"><div><small>EXPERIMENT OUTPUT</small><h3>Run summary</h3></div><span>{job.experiment_name} · {job.job_id}</span></div><div className="table-wrap"><table><thead><tr><th>ALGORITHM</th><th>FUNCTION</th><th>DIMENSION</th><th>BEST</th><th>MEAN</th><th>STD</th><th>SUCCESS</th><th>MEAN TIME</th></tr></thead><tbody>{groupedSummary.map((r, i) => <tr key={`${r.algorithm}-${r.function}-${i}`}><td><b>{r.algorithm}</b></td><td>{r.function}</td><td>D={r.dimension ?? "—"}</td><td className="mono">{fmt(r.best, 7)}</td><td className="mono">{fmt(r.mean, 7)}</td><td className="mono">{fmt(r.std_sample, 5)}</td><td>{r.success_count}/{r.runs} <small>({fmt(r.success_rate * 100, 1)}%)</small></td><td>{fmt(r.mean_runtime_seconds, 3)} s</td></tr>)}</tbody></table></div><p className="table-note">Descriptive statistics only. Statistical significance testing and multiple-comparison correction are separate analysis steps.</p></div>}
        </section>}


        {view === "Algorithms" && <section className="page-content">
          <div className="eyebrow">LIBRARY / OPTIMIZATION METHODS / PARAMETER DESIGNER</div>
          <div className="page-title-row">
            <div>
              <h1>Algorithm <span>Explorer & Designer</span></h1>
              <p className="lead">Inspect the implemented update rules, edit supported parameters, and save reproducible local profiles.</p>
            </div>
            <button className="ghost-button" onClick={refreshCatalog}><RefreshCw size={14}/> Refresh catalog</button>
          </div>

          <div className="algorithm-workspace">
            <aside className="algorithm-library panel">
              <div className="algorithm-library-heading">
                <div><small>ALGORITHM LIBRARY</small><b>{algorithms.length} available entries</b></div>
                <span>{algorithms.filter(item => item.is_custom).length} custom</span>
              </div>
              <label className="algorithm-search">
                <Search size={14}/>
                <input value={algorithmSearch} onChange={e => setAlgorithmSearch(e.target.value)}
                  placeholder="Search algorithms…"/>
              </label>
              <div className="algorithm-library-list">
                {filteredAlgorithms.map(item => (
                  <button key={item.id}
                    className={`algorithm-library-item ${selectedAlgorithmId === item.id ? "active" : ""}`}
                    onClick={() => {
                      setSelectedAlgorithmId(item.id);
                      setProfileMessage("");
                      setProfileError("");
                    }}>
                    <span className="algorithm-library-icon"><BrainCircuit size={16}/></span>
                    <span><b>{item.display_name || item.name}</b><small>{tr(item.family, locale)} · {item.base_algorithm}</small></span>
                    {item.is_custom && <em>PROFILE</em>}
                  </button>
                ))}
                {filteredAlgorithms.length === 0 && <div className="algorithm-empty">No algorithms match this search.</div>}
              </div>
              <div className="algorithm-library-foot">
                <span className="status-dot"/> Only registered implementations and saved parameter profiles are selectable in experiments.
              </div>
            </aside>

            {selectedAlgorithm && <div className="algorithm-detail-column">
              <div className="panel algorithm-detail-panel">
                <div className="algorithm-detail-title">
                  <div>
                    <span className="algorithm-kicker">{selectedAlgorithm.family.toUpperCase()} / {selectedAlgorithm.base_algorithm}</span>
                    <h2>{selectedAlgorithm.display_name || selectedAlgorithm.name}</h2>
                    <p>{tr(selectedAlgorithm.description, locale)}</p>
                  </div>
                  <span className={`algorithm-status ${selectedAlgorithm.is_custom ? "custom" : ""}`}>
                    {selectedAlgorithm.is_custom ? "LOCAL PROFILE" : "IMPLEMENTED"}
                  </span>
                </div>

                <div className="algorithm-equation">
                  <div><Code2 size={14}/> UPDATE EQUATION</div>
                  <code>{selectedAlgorithm.equation}</code>
                  <p>{selectedAlgorithm.update_rule}</p>
                </div>

                <div className="algorithm-reference-grid">
                  <div><small>METHOD FAMILY</small><b>{selectedAlgorithm.family}</b></div>
                  <div><small>COMPUTATIONAL WORK</small><b>{selectedAlgorithm.complexity}</b></div>
                  <div><small>IMPLEMENTATION</small><b>{selectedAlgorithm.base_algorithm}</b></div>
                </div>

                <div className="algorithm-pseudocode">
                  <div className="algorithm-section-heading"><BookOpen size={15}/><b>Algorithm workflow</b></div>
                  <ol>{selectedAlgorithm.pseudocode.map((line, index) =>
                    <li key={`${selectedAlgorithm.id}-${index}`}><code>{line}</code></li>
                  )}</ol>
                </div>

                <div className="algorithm-scientific-note">
                  <CheckCircle2 size={16}/><span>{selectedAlgorithm.scientific_note}</span>
                </div>
              </div>

              <div className="panel parameter-designer">
                <div className="parameter-heading">
                  <div><span className="algorithm-kicker">CONFIGURATION WORKSPACE</span><h3>Parameter Designer</h3>
                    <p>Edit the parameters supported by this implementation. Values are validated by the API before saving.</p></div>
                  <SlidersHorizontal size={19}/>
                </div>

                {selectedAlgorithm.parameters.length > 0 ? <>
                  <label className="profile-name-field">Profile name
                    <input value={profileName} onChange={e => setProfileName(e.target.value)}
                      maxLength={48} placeholder="e.g. PSO - High Exploration"/>
                  </label>
                  <div className="parameter-grid">
                    {selectedAlgorithm.parameters.map(parameter => {
                      const value = algorithmDraft[parameter.key] ?? parameter.value;
                      const update = (next: number | boolean | string) => setAlgorithmDraft(current => ({ ...current, [parameter.key]: next }));
                      return <label className="parameter-field" key={parameter.key}>
                        <span><b>{tr(parameter.label, locale)}</b><em>{parameter.key}</em></span>
                        {parameter.type === "boolean" ? <input type="checkbox" checked={Boolean(value)} onChange={e => update(e.target.checked)}/>
                          : parameter.type === "select" ? <select value={String(value)} onChange={e => update(parameter.options?.find(option => String(option) === e.target.value) ?? e.target.value)}>
                            {(parameter.options || []).map(option => <option key={String(option)} value={String(option)}>{String(option)}</option>)}
                          </select>
                          : parameter.type === "string" ? <input type="text" value={String(value)} onChange={e => update(e.target.value)}/>
                          : <input type="number" min={parameter.min} max={parameter.max} step={parameter.step}
                            value={Number(value)} onChange={e => update(e.target.value === "" ? Number(parameter.default) : Number(e.target.value))}/>}
                        <small>{tr(parameter.description, locale)}</small>
                        {(parameter.min != null || parameter.max != null) && <span className="parameter-range">Range: {parameter.min ?? "—"} – {parameter.max ?? "—"} · Default: {String(parameter.default)}</span>}
                      </label>;
                    })}
                  </div>
                  <div className="profile-actions">
                    {selectedAlgorithm.source?.startsWith("entry-point:") || selectedAlgorithm.parameters.some(parameter => !["integer", "number"].includes(parameter.type))
                      ? <span className="table-note">This plugin schema is configurable per experiment. Saved profiles currently store numeric built-in settings only.</span>
                      : selectedAlgorithm.is_custom
                      ? <button className="primary-button" disabled={profileSaving || profileName.trim().length < 2}
                          onClick={() => persistAlgorithmProfile("update")}><Save size={14}/> Update profile</button>
                      : <button className="primary-button" disabled={profileSaving || profileName.trim().length < 2 || Boolean(selectedAlgorithm.source?.startsWith("entry-point:")) || selectedAlgorithm.parameters.some(parameter => !["integer", "number"].includes(parameter.type))}
                          onClick={() => persistAlgorithmProfile("create")}><Save size={14}/> Save as custom profile</button>}
                    <button className="ghost-button" disabled={profileSaving || profileName.trim().length < 2 || Boolean(selectedAlgorithm.source?.startsWith("entry-point:")) || selectedAlgorithm.parameters.some(parameter => !["integer", "number"].includes(parameter.type))}
                      onClick={() => persistAlgorithmProfile("create")}><Copy size={14}/> Save a copy</button>
                    {selectedAlgorithm.is_custom && <button className="danger-button" disabled={profileSaving}
                      onClick={deleteAlgorithmProfile}><Trash2 size={14}/> Delete profile</button>}
                  </div>
                </> : <div className="no-parameters">
                  <Settings2 size={20}/><b>No tunable parameters exposed</b>
                  <span>This implementation does not expose editable numerical parameters through the built-in profile schema.</span>
                </div>}

                {profileMessage && <div className="profile-feedback success"><CheckCircle2 size={14}/>{profileMessage}</div>}
                {profileError && <div className="profile-feedback error">{profileError}</div>}
                <div className="designer-safety-note">
                  Profiles store validated numerical settings only. MORP does not execute Python code entered through the browser. New algorithm source implementations must be added as reviewed plugins/modules and registered in the codebase.
                </div>
                <button className="text-button use-algorithm-button" onClick={addAlgorithmToExperiment}>
                  Add this algorithm/profile to Experiment Studio <ChevronRight size={14}/>
                </button>
              </div>
            </div>}
          </div>
          <div className="honesty-note"><CheckCircle2 size={17}/> MORP currently ships eight built-in implementations: Random Search, PSO, DE/rand/1/bin, GWO, WOA, ABC, real-coded GA and SA. Additional implementations can be discovered through the documented morp.algorithms Python entry-point group. Saved profiles are validated parameter configurations, not newly invented algorithms.</div>
        </section>}


        {view === "Benchmarks" && <section className="page-content">
          <div className="eyebrow">LIBRARY / FUNCTION LANDSCAPES / BENCHMARK ECOSYSTEM</div>
          <div className="page-title-row">
            <div>
              <h1>Benchmark &amp; CEC <span>Explorer</span></h1>
              <p className="lead">Select multiple benchmark suites, provider-supported CEC years, declared tracks and individual functions. Filter by scientific metadata and send selected functions to Experiment Studio.</p>
            </div>
            <div className="dimension-control">
              <label>Experiment dimension (D)
                <input type="number" min={2} max={10000} value={dimension}
                  onChange={e => setDimension(Math.max(2, Number(e.target.value)))}/>
              </label>
              {selectedSuites.some(id => ["cec-2021", "cec-2022"].includes(id)) && <span className="suite-provider-note">CEC 2021/2022 standard dimensions: D=10 or D=20. <button type="button" className="text-button" onClick={() => { setDimension(10); setExperimentDimensions("10"); setExperimentPlan(null); }}>Use D=10</button> <button type="button" className="text-button" onClick={() => { setDimension(20); setExperimentDimensions("20"); setExperimentPlan(null); }}>Use D=20</button></span>}
              {selectedSuites.includes("cec-2010") && <span className="suite-provider-note">CEC 2010 full 20-function suite: <button type="button" className="text-button" onClick={() => { setDimension(100); setExperimentDimensions("100"); setExperimentPlan(null); }}>Use D=100</button></span>}
            </div>
          </div>

          <div className="suite-status-panel panel">
            <div className="suite-status-heading">
              <div><small>DYNAMIC BENCHMARK SUITE REGISTRY</small><h3>Select one or more suites at D = {dimension}</h3></div>
              <div className="suite-selection-actions">
                <span>{selectedSuites.length} selected · {benchmarks.length} functions loaded</span>
                <button className="text-button" onClick={() => setSelectedSuites(benchmarkSuites.map(item => item.id))}>Select all</button>
                <button className="text-button" onClick={() => setSelectedSuites([])}>Clear</button>
              </div>
            </div>
            <div className="suite-status-grid">
              {benchmarkSuites.map(suite => (
                <label className={`suite-status-card suite-select-card ${suite.is_executable ? "available" : "optional"} ${selectedSuites.includes(suite.id) ? "selected" : ""}`} key={suite.id}>
                  <div>
                    <input type="checkbox" checked={selectedSuites.includes(suite.id)}
                      onChange={() => {
                        const addingSuite = !selectedSuites.includes(suite.id);
                        setSelectedSuites(current => current.includes(suite.id)
                          ? current.filter(id => id !== suite.id) : [...current, suite.id]);
                        // CEC 2021/2022 only expose the bundled single-objective
                        // functions at D=10 or D=20. Do not leave a newly selected
                        // suite silently empty when the current protocol is D=30.
                        if (addingSuite && ["cec-2021", "cec-2022"].includes(suite.id)
                          && ![10, 20].includes(dimension)) {
                          setDimension(10);
                          setExperimentDimensions("10");
                          setExperimentPlan(null);
                        }
                      }}/>
                    <b>{suite.name}</b>
                    <span className={`suite-status-pill ${suite.is_executable ? "ready" : ""} ${suite.status === "partial" ? "partial" : ""}`}>
                      {suite.status === "partial" ? (locale === "fa" ? "پوشش ناقص" : "PARTIAL")
                        : suite.is_executable ? (locale === "fa" ? "قابل اجرا" : "AVAILABLE")
                        : locale === "fa" ? tr((suite.status || "OPTIONAL").replace(/_/g, " "), locale)
                        : (suite.status || "OPTIONAL").replace(/_/g, " ").toUpperCase()}
                    </span>
                  </div>
                  <small>{suite.function_count} {locale === "fa" ? "تابع قابل اجرا" : "executable functions"}{suite.discovered_count != null ? ` · ${suite.discovered_count} ${locale === "fa" ? "شناسایی‌شده" : "discovered"}` : ""}{suite.skipped_count ? ` · ${suite.skipped_count} ${locale === "fa" ? "ردشده" : "skipped"}` : ""}</small>
                  <small>{suite.provider} · {suite.license_note}</small>
                  {suite.dimension_note && <small className="suite-provider-note">{suite.dimension_note}</small>}
                </label>
              ))}
            </div>
            {catalogLoading && <div className="catalog-loading"><RefreshCw size={14} className="spin"/> Loading selected suites and function metadata…</div>}
            {catalogError && <p className="suite-provider-note">{locale === "fa" ? tr(catalogError, locale) : catalogError}</p>}
            {catalogNotice && <p className="suite-provider-note">{locale === "fa" ? tr(catalogNotice, locale) : catalogNotice}</p>}
            <p className="suite-provider-note">{locale === "fa"
              ? "کد و داده‌های مجموعه‌های CEC پشتیبانی‌شده همراه MORP ارائه شده‌اند و برای دریافت توابع نیازی به دانلود جداگانه نیست. تعداد توابع قابل اجرا به ابعاد رسمی هر مجموعه بستگی دارد؛ این پوشش به معنی پشتیبانی از تمام Trackهای چندهدفه، مقید و گسسته CEC نیست."
              : "CEC provider source and data ship with MORP; no separate benchmark download is required. Executable function counts depend on each suite's supported dimensions. This does not claim coverage of every multiobjective, constrained or discrete CEC track."}</p>
          </div>

          <div className="explorer-toolbar panel benchmark-filter-toolbar">
            <label className="explorer-search">
              <span>Search selected functions</span>
              <input value={explorerSearch} onChange={e => setExplorerSearch(e.target.value)}
                placeholder="Search name, suite, landscape, track…"/>
            </label>
            <label className="function-id-filter">
              <span>CEC Function ID</span>
              <input type="number" min={1} value={functionIdFilter}
                onChange={e => setFunctionIdFilter(e.target.value)} placeholder="Any"/>
            </label>
            <div className="explorer-actions">
              <button className="ghost-button" onClick={() => setSelectedBenchmarks(current => [...new Set([...current, ...filteredBenchmarks.map(item => item.name)])])}>Add visible to experiment</button>
              <button className="ghost-button" onClick={() => setCompareFunctions(benchmarks.slice(0, 6).map(b => b.name))}>Compare first 6</button>
              <button className="ghost-button" onClick={() => setCompareFunctions([])}>Clear comparison</button>
            </div>
          </div>

          <div className="benchmark-tag-filter-panel panel">
            <div className="benchmark-filter-group">
              <b>Landscape classification</b>
              <div className="benchmark-filter-options">
                {landscapeTagOptions.map(tag => <label key={tag.id}>
                  <input type="checkbox" checked={benchmarkTagFilters.includes(tag.id)}
                    onChange={() => setBenchmarkTagFilters(current => current.includes(tag.id)
                      ? current.filter(value => value !== tag.id) : [...current, tag.id])}/>
                  <span>{tr(tag.label, locale)}</span>
                </label>)}
              </div>
            </div>
            <div className="benchmark-filter-group">
              <b>Separability</b>
              <div className="benchmark-filter-options">
                {separabilityTagOptions.map(tag => <label key={tag.id}>
                  <input type="checkbox" checked={benchmarkTagFilters.includes(tag.id)}
                    onChange={() => setBenchmarkTagFilters(current => current.includes(tag.id)
                      ? current.filter(value => value !== tag.id) : [...current, tag.id])}/>
                  <span>{tr(tag.label, locale)}</span>
                </label>)}
              </div>
            </div>
            {availableBenchmarkTracks.length > 0 && <div className="benchmark-filter-group">
              <b>Provider-declared CEC tracks</b>
              <div className="benchmark-filter-options">
                {availableBenchmarkTracks.map(track => <label key={track}>
                  <input type="checkbox" checked={benchmarkTrackFilters.includes(track)}
                    onChange={() => setBenchmarkTrackFilters(current => current.includes(track)
                      ? current.filter(value => value !== track) : [...current, track])}/>
                  <span>{track}</span>
                </label>)}
              </div>
            </div>}
            <div className="benchmark-filter-summary">
              <span>{filteredBenchmarks.length} matching functions · {selectedBenchmarks.length} selected for experiment</span>
              <button className="text-button" onClick={() => { setBenchmarkTagFilters([]); setBenchmarkTrackFilters([]); setFunctionIdFilter(""); setExplorerSearch(""); }}>Clear filters</button>
              <button className="primary-button" onClick={() => setView("Experiments")} disabled={!selectedBenchmarks.length}>Use {selectedBenchmarks.length} selected in Experiment Studio</button>
            </div>
          </div>

          <div className="function-library-grid">
            {filteredBenchmarks.map(b => (
              <article key={b.name} className={`function-library-card ${explorerName === b.name ? "selected" : ""}`}>
                <button className="function-card-main" onClick={() => setExplorerName(b.name)}>
                  <span className="function-card-kicker">{b.suite} · EXECUTABLE</span>
                  <b>{b.name}</b>
                  <span className="function-card-landscape">{tr(b.landscape, locale)}</span>
                  <small>Search domain [{fmt(b.lower_bound, 3)}, {fmt(b.upper_bound, 3)}] · f* = {fmt(b.optimum, 5)}</small>
                  {b.track && <small>Track: {b.track}</small>}
                </button>
                <label className="compare-check">
                  <input type="checkbox" checked={selectedBenchmarks.includes(b.name)}
                    onChange={() => setSelectedBenchmarks(current => current.includes(b.name)
                      ? current.filter(name => name !== b.name) : [...current, b.name])}/>
                  <span>Add to experiment</span>
                </label>
                <label className="compare-check">
                  <input type="checkbox" checked={compareFunctions.includes(b.name)}
                    disabled={!compareFunctions.includes(b.name) && compareFunctions.length >= 6}
                    onChange={() => setCompareFunctions(current =>
                      current.includes(b.name) ? current.filter(name => name !== b.name) : current.length < 6 ? [...current, b.name] : current
                    )}/>
                  <span>Compare landscape</span>
                </label>
              </article>
            ))}
            {!catalogLoading && filteredBenchmarks.length === 0 && <div className="empty-monitor"><b>No functions match this selection.</b><p>Select an executable suite or clear the current filters. Run MORP through its launcher and approve the first-run CEC provider installation.</p></div>}
          </div>

          {selectedBenchmark && <div className="explorer-detail panel">
            <div className="explorer-detail-heading">
              <div>
                <span className="function-card-kicker">FUNCTION PROFILE / {selectedBenchmark.suite.toUpperCase()}</span>
                <h2>{selectedBenchmark.name}</h2>
                <p>{tr(selectedBenchmark.description, locale)}</p>
              </div>
              <button className="primary-button" onClick={() => {
                setSelectedBenchmarks([selectedBenchmark.name]);
                setView("Experiments");
              }}><Play size={15}/> Use in Experiment Studio</button>
            </div>

            <div className="equation-panel">
              <span>MATHEMATICAL DEFINITION</span>
              <code>{selectedBenchmark.equation}</code>
              <small>Global optimum: {selectedBenchmark.optimum_position} · f(x*) = {fmt(selectedBenchmark.optimum, 8)}</small>
            </div>

            <div className="function-property-grid">
              <div><small>SEARCH DOMAIN</small><b>[{fmt(selectedBenchmark.lower_bound, 3)}, {fmt(selectedBenchmark.upper_bound, 3)}]ᴰ</b></div>
              <div><small>LANDSCAPE</small><b>{tr(selectedBenchmark.landscape, locale)}</b></div>
              <div><small>SEPARABILITY</small><b>{tr(selectedBenchmark.separability, locale)}</b></div>
              <div><small>CONVEXITY</small><b>{tr(selectedBenchmark.convexity, locale)}</b></div>
              <div><small>REGULARITY</small><b>{tr(selectedBenchmark.smoothness, locale)}</b></div>
              <div><small>ACTIVE DIMENSION</small><b>D = {dimension}</b></div>
            </div>

            <div className="surface-heading">
              <div><small>LANDSCAPE VISUALIZATION</small><h3>Explore the objective surface</h3></div>
              <label>Grid resolution
                <select value={plotResolution} onChange={e => setPlotResolution(Number(e.target.value))}>
                  <option value={21}>21 × 21 · Fast</option>
                  <option value={31}>31 × 31 · Balanced</option>
                  <option value={41}>41 × 41 · Detailed</option>
                  <option value={51}>51 × 51 · High detail</option>
                </select>
              </label>
            </div>

            {surfaceLoading && <div className="surface-loading"><RefreshCw size={15} className="spin"/> Computing objective landscape…</div>}
            {surfaceError && <div className="error-banner">{surfaceError}</div>}
            {surfaceData[explorerName] && surfaceData[explorerName].dimension === dimension &&
              surfaceData[explorerName].resolution === plotResolution && <div className="surface-grid">
                <div className="surface-card">
                  <div className="surface-card-heading"><b>2D landscape heatmap</b><span>TOP-DOWN VIEW</span></div>
                  <FunctionPlot surface={surfaceData[explorerName]} mode="heatmap" locale={locale}/>
                </div>
                <div className="surface-card">
                  <div className="surface-card-heading"><b>3D objective surface</b><span>ROTATABLE PROJECTION</span></div>
                  <FunctionPlot surface={surfaceData[explorerName]} mode="surface" locale={locale}/>
                </div>
              </div>}
            <div className="plot-method-note">
              <b>How to read this plot:</b> the first two coordinates (x₁ and x₂) vary over the visualization window.
              For D greater than 2, all remaining coordinates are fixed at their known global-optimum coordinate.
              {` ${tr(selectedBenchmark.plot_note, locale)}`}
            </div>
          </div>}

          {compareFunctions.length > 0 && <div className="comparison-panel panel">
            <div className="surface-heading">
              <div><small>MULTI-FUNCTION COMPARISON</small><h3>Selected landscapes ({compareFunctions.length})</h3></div>
              <span>Each plot uses its own color scale; compare shape, not absolute color intensity.</span>
            </div>
            <div className="comparison-grid">
              {compareFunctions.map(name => {
                const item = benchmarks.find(b => b.name === name);
                const surface = surfaceData[name];
                return <article className="comparison-card" key={name}>
                  <div><b>{name}</b><small>{item?.landscape || "Classical function"}</small></div>
                  {surface && surface.dimension === dimension && surface.resolution === plotResolution
                    ? <FunctionPlot surface={surface} mode="heatmap" compact locale={locale}/>
                    : <div className="plot-empty">{surfaceLoading ? "Loading…" : "Surface not available."}</div>}
                  <button className="text-button" onClick={() => setExplorerName(name)}>Inspect function <ChevronRight size={13}/></button>
                </article>;
              })}
            </div>
          </div>}

          <div className="honesty-note">
            <CheckCircle2 size={17}/>
            The classical suite contains 17 built-in executable functions. CEC functions are loaded only for explicitly selected provider-supported years and the requested dimension. Track and landscape labels are shown only when declared by the installed provider; provider-backed implementations remain identified as third-party.
          </div>
        </section>}

        {view === "Analytics" && <section className="page-content">
          <div className="eyebrow">RESEARCH EVIDENCE / EXPERIMENT ANALYTICS</div>
          <div className="page-title-row">
            <div><h1>Experiment <span>Analytics</span></h1>
              <p className="lead">Compare aligned convergence, population spread, descriptive ranks and paired statistical evidence from archived runs.</p></div>
            <button className="ghost-button" onClick={refreshAnalyticsArchive}><RefreshCw size={14}/> Refresh archive</button>
          </div>
          <div className="analytics-toolbar panel">
            <label>Completed experiment
              <select value={selectedAnalyticsJobId} onChange={e => {
                setSelectedAnalyticsJobId(e.target.value);
                setAnalyticsData(null);
              }}>
                <option value="">Select a completed experiment…</option>
                {analyticsJobs.map(item => <option key={item.job_id} value={item.job_id}>
                  {item.experiment_name} · {item.study_type || "standard"} · {item.job_id}
                </option>)}
              </select>
            </label>
            {analyticsData && <label>Benchmark
              <select value={analyticsBenchmark} onChange={e => setAnalyticsBenchmark(e.target.value)}>
                {analyticsData.benchmarks.map(name => <option key={name} value={name}>{name}</option>)}
              </select>
            </label>}
          </div>
          {!analyticsArchiveLoaded && <div className="panel analytics-empty"><RefreshCw size={20} className="spin"/> Loading completed experiment archive…</div>}
          {analyticsLoading && <div className="panel analytics-empty"><RefreshCw size={20} className="spin"/> Building aligned analysis from archived run data…</div>}
          {analyticsError && <div className="error-banner">{analyticsError}</div>}
          {analyticsArchiveLoaded && !analyticsLoading && analyticsJobs.length === 0 && <div className="panel analytics-empty">
            <Database size={25}/><b>No completed experiments found</b>
            <p>Run an experiment or an ablation study first. Completed runs are retained in the local results archive.</p>
            <button className="primary-button" onClick={() => setView("Experiments")}>Open Experiment Studio</button>
          </div>}
          {!analyticsLoading && analyticsData && <>
            <div className="analytics-kpi-grid">
              <article className="analytics-kpi"><small>ALGORITHMS</small><b>{analyticsData.protocol.algorithm_count}</b><span>registered methods / profiles</span></article>
              <article className="analytics-kpi"><small>BENCHMARKS</small><b>{analyticsData.protocol.benchmark_count}</b><span>objective functions</span></article>
              <article className="analytics-kpi"><small>RUNS PER CELL</small><b>{analyticsData.protocol.runs}</b><span>nominal independent seeds</span></article>
              <article className="analytics-kpi"><small>NFE BUDGET</small><b>{fmt(analyticsData.protocol.max_evals,0)}</b><span>objective evaluations per run</span></article>
            </div>
            <div className="analytics-section-heading">
              <div><small>CONVERGENCE BEHAVIOUR</small><h2>{analyticsBenchmark} · Best-so-far</h2></div>
              <span>Mean across independent runs</span>
            </div>
            <MetricLineChart title={locale === "fa" ? "مقایسه همگرایی" : "Convergence comparison"}
              subtitle={locale === "fa" ? "میانگین بهترین مقدار تا این نقطه روی شبکه مشترک NFE؛ نوار سایه‌دار بازه بین چارکی ۲۵ تا ۷۵ درصد را نشان می‌دهد. مقدار کمتر بهتر است." : "Mean best-so-far at a common NFE grid; shaded band shows the interquartile range (25th–75th percentile). Lower is better."}
              yLabel={locale === "fa" ? "میانگین بهترین برازندگی" : "Mean best fitness"} series={convergenceSeries} locale={locale}/>
            <MetricLineChart title={locale === "fa" ? "تنوع جمعیت" : "Population diversity"}
              subtitle={locale === "fa" ? "میانگین نرمال‌شده فاصله از مرکز جمعیت. جست‌وجوی تصادفی به دلیل نداشتن جمعیت پایدار حذف شده است." : "Normalized mean distance from the population centroid. Random Search is excluded because it has no persistent population."}
              yLabel={locale === "fa" ? "پراکندگی نرمال‌شده" : "Normalized spread"} series={diversitySeries} locale={locale}/>
            <div className="panel analytics-table-panel">
              <div className="section-heading results-heading"><div><small>DESCRIPTIVE PERFORMANCE</small><h3>Per-benchmark summary</h3></div><span>{analyticsData.experiment_name}</span></div>
              <div className="table-wrap"><table><thead><tr><th>ALGORITHM</th><th>BENCHMARK</th><th>MEAN FITNESS</th><th>MEDIAN</th><th>SD</th><th>95% CI</th><th>SUCCESS</th><th>RANK</th></tr></thead>
                <tbody>{analyticsData.summary.filter(row => row.benchmark === analyticsBenchmark).map((row,index) =>
                  <tr key={`${row.algorithm_id}-${row.benchmark}-${index}`}><td><b>{row.algorithm}</b></td><td>{row.benchmark}</td>
                    <td className="mono">{fmt(row.mean_fitness,7)}</td><td className="mono">{fmt(row.median_fitness,7)}</td>
                    <td className="mono">{fmt(row.std_fitness,5)}</td><td className="mono">[{fmt(row.mean_ci.lower,6)}, {fmt(row.mean_ci.upper,6)}]</td><td>{row.success_count}/{row.runs} ({fmt(row.success_rate*100,1)}%)</td>
                    <td><span className="rank-chip">{fmt(row.benchmark_rank,2)}</span></td></tr>
                )}</tbody></table></div>
            </div>
            <div className="analytics-two-column">
              <div className="panel analytics-table-panel">
                <div className="section-heading results-heading"><div><small>ACROSS-BENCHMARK SUMMARY</small><h3>Average ranks</h3></div><Trophy size={18}/></div>
                <div className="table-wrap"><table><thead><tr><th>RANK</th><th>ALGORITHM</th><th>AVG. RANK</th><th>BENCHMARKS</th></tr></thead>
                  <tbody>{analyticsData.overall_ranking.map(row => <tr key={row.algorithm_id}><td>{row.rank}</td><td><b>{row.algorithm}</b></td><td className="mono">{fmt(row.average_rank,3)}</td><td>{row.benchmarks_ranked}</td></tr>)}</tbody></table></div>
                <p className="table-note">Each benchmark contributes one rank based on mean final fitness. Lower average rank is better; this is descriptive, not an inferential test.</p>
              </div>
              <div className="panel analytics-table-panel">
                <div className="section-heading results-heading"><div><small>OMNIBUS TEST</small><h3>Friedman results</h3></div><Sigma size={18}/></div>
                <div className="table-wrap"><table><thead><tr><th>BENCHMARK</th><th>BLOCKS</th><th>χ²</th><th>KENDALL W</th><th>p-VALUE</th></tr></thead>
                  <tbody>{analyticsData.friedman.length > 0
                    ? analyticsData.friedman.map(row => <tr key={row.benchmark}><td><b>{row.benchmark}</b></td><td>{row.n_blocks}</td><td className="mono">{fmt(row.statistic,4)}</td><td className="mono">{fmt(row.kendall_w,4)}</td><td className="mono">{fmt(row.p_value,5)}</td></tr>)
                    : <tr><td colSpan={5}>No eligible Friedman test (requires 3+ algorithms and at least 2 common seeds).</td></tr>}</tbody></table></div>
                <p className="table-note">Friedman uses only seeds common to every algorithm in each benchmark. Kendall W is the omnibus effect size (0–1).</p>
              </div>
            </div>
            <div className="panel analytics-table-panel">
              <div className="section-heading results-heading"><div><small>PAIRED POST-HOC TESTS</small><h3>Wilcoxon + Holm correction</h3></div><GitCompare size={18}/></div>
              <div className="table-wrap"><table><thead><tr><th>BENCHMARK</th><th>ALGORITHM A</th><th>ALGORITHM B</th><th>N</th><th>NONZERO N</th><th>p-VALUE</th><th>HOLM p</th><th>RANK-BISERIAL</th><th>HEDGES gz</th><th>95% CI · A−B</th></tr></thead>
                <tbody>{analyticsData.pairwise.filter(row => row.benchmark === analyticsBenchmark).length > 0
                  ? analyticsData.pairwise.filter(row => row.benchmark === analyticsBenchmark).map((row,index) =>
                    <tr key={`${row.algorithm_a}-${row.algorithm_b}-${index}`}><td>{row.benchmark}</td><td>{row.algorithm_a}</td><td>{row.algorithm_b}</td>
                      <td>{row.n}</td><td>{row.n_nonzero ?? row.n}</td><td className="mono">{fmt(row.p_value,5)}</td><td className="mono">{fmt(row.p_value_holm,5)}</td>
                      <td className="mono">{fmt(row.rank_biserial,4)}</td><td className="mono">{fmt(row.hedges_gz,4)}</td><td className="mono">[{fmt(row.mean_difference_ci.lower,6)}, {fmt(row.mean_difference_ci.upper,6)}]</td></tr>
                  )
                  : <tr><td colSpan={10}>No eligible paired comparisons (requires at least 2 common seeds per pair).</td></tr>}</tbody></table></div>
              <p className="table-note">Difference = A − B. Positive rank-biserial values indicate A had higher (worse) objective values for minimization. Holm correction is applied within each benchmark.</p>
            </div>
            <div className="analytics-download-row">
              <a href={`${API}/experiments/jobs/${selectedAnalyticsJobId}/files/analytics.json`}><Download size={14}/> analytics.json</a>
              <a href={`${API}/experiments/jobs/${selectedAnalyticsJobId}/files/analysis_report.md`}><FileText size={14}/> analysis_report.md</a>
              <a href={`${API}/experiments/jobs/${selectedAnalyticsJobId}/files/runs.csv`}><Download size={14}/> runs.csv</a>
              <a href={`${API}/experiments/jobs/${selectedAnalyticsJobId}/files/convergence.csv`}><Download size={14}/> convergence.csv</a>
            </div>
            <div className="honesty-note"><CheckCircle2 size={17}/><span>{analyticsData.diversity_definition} Statistical significance does not establish practical importance; inspect the raw runs and protocol before making research claims.</span></div>
            {analyticsData.warnings.length > 0 && <div className="analytics-warning"><b>Analysis limitations</b><ul>{analyticsData.warnings.map((warning,index) => <li key={index}>{warning}</li>)}</ul></div>}
          </>}
        </section>}

        {view === "Ablation" && <section className="page-content">
          <div className="eyebrow">CONTROLLED EXPERIMENTS / COMPONENT CONTRIBUTION</div>
          <div className="page-title-row">
            <div><h1>PSO Component <span>Ablation</span></h1>
              <p className="lead">Measure the effect of removing one PSO component at a time under a shared seed and evaluation protocol.</p></div>
            <span className="algorithm-status">FOUR CONTROLLED VARIANTS</span>
          </div>
          <div className="ablation-intro panel">
            <div className="ablation-intro-icon"><GitCompare size={22}/></div>
            <div><b>One component changes per ablation variant</b>
              <p>Baseline PSO is compared with no inertia, no personal-best attraction, and no global-best attraction. Other base parameters, benchmarks, budgets and seed sequences are held constant.</p></div>
          </div>
          <div className="ablation-layout">
            <div className="panel ablation-form">
              <div className="panel-heading"><div><span className="step">01</span><div><h3>Ablation protocol</h3><p>Use at least two independent runs for paired statistical analysis.</p></div></div><SlidersHorizontal size={18}/></div>
              <div className="form-grid">
                <label>Experiment name<input value={ablationName} onChange={e => setAblationName(e.target.value)} maxLength={64}/></label>
                <label>Dimension (D)<input type="number" min={2} max={10000} value={ablationDimension} onChange={e => setAblationDimension(Math.max(2,Number(e.target.value)))}/></label>
                <label>Independent runs<input type="number" min={2} max={1000} value={ablationRuns} onChange={e => setAblationRuns(Math.max(2,Number(e.target.value)))}/></label>
                <label>Max objective evaluations<input type="number" min={2} max={10000000} value={ablationMaxEvals} onChange={e => setAblationMaxEvals(Math.max(2,Number(e.target.value)))}/></label>
                <label>Population size<input type="number" min={2} max={10000} disabled={!!ablationProfileId}
                  value={ablationParameterValue("population_size",ablationPopulationSize)}
                  onChange={e => setAblationPopulationSize(Math.max(2,Number(e.target.value)))}/></label>
                <label>Base random seed<input type="number" value={ablationSeed} onChange={e => setAblationSeed(Number(e.target.value))}/></label>
                <label className="ablation-profile-field">Base PSO profile
                  <select value={ablationProfileId} onChange={e => setAblationProfileId(e.target.value)}>
                    <option value="">Use values below</option>
                    {algorithms.filter(item => item.is_custom && item.base_algorithm === "PSO").map(item =>
                      <option key={item.id} value={item.id}>{item.name}</option>
                    )}
                  </select>
                </label>
              </div>
              <div className={`ablation-parameter-grid ${ablationProfileId ? "disabled" : ""}`}>
                <label>Initial inertia (ω₀)<input type="number" min={0} max={1.5} step={0.05} disabled={!!ablationProfileId} value={ablationParameterValue("inertia_start",ablationInertiaStart)} onChange={e => setAblationInertiaStart(Number(e.target.value))}/></label>
                <label>Final inertia (ω₁)<input type="number" min={0} max={1.5} step={0.05} disabled={!!ablationProfileId} value={ablationParameterValue("inertia_end",ablationInertiaEnd)} onChange={e => setAblationInertiaEnd(Number(e.target.value))}/></label>
                <label>Cognitive coefficient (c₁)<input type="number" min={0} max={10} step={0.1} disabled={!!ablationProfileId} value={ablationParameterValue("cognitive",ablationCognitive)} onChange={e => setAblationCognitive(Number(e.target.value))}/></label>
                <label>Social coefficient (c₂)<input type="number" min={0} max={10} step={0.1} disabled={!!ablationProfileId} value={ablationParameterValue("social",ablationSocial)} onChange={e => setAblationSocial(Number(e.target.value))}/></label>
              </div>
              <div className="panel-heading ablation-benchmark-heading"><div><span className="step">02</span><div><h3>Choose benchmarks</h3><p>The same selected functions are used for every variant (maximum six per study).</p></div></div>
                <div className="selection-actions"><button onClick={() => setAblationBenchmarks(benchmarks.slice(0, 6).map(item => item.name))}>Select first 6</button><button onClick={() => setAblationBenchmarks([])}>Clear</button></div></div>
              <div className="choice-grid benchmark-grid">
                {benchmarks.map(item => <label key={item.name} className={`choice-card benchmark-choice ${ablationBenchmarks.includes(item.name) ? "checked" : ""}`}>
                  <input type="checkbox" checked={ablationBenchmarks.includes(item.name)}
                    disabled={!ablationBenchmarks.includes(item.name) && ablationBenchmarks.length >= 6}
                    onChange={() => setAblationBenchmarks(current => current.includes(item.name)
                      ? current.filter(name => name !== item.name)
                      : current.length < 6 ? [...current, item.name] : current)}/>
                  <span className="custom-check"><Check size={12}/></span><span className="choice-copy"><b>{item.name}</b><small>{tr(item.family, locale)}</small>
                    <em>Bounds [{fmt(item.lower_bound,2)}, {fmt(item.upper_bound,2)}]</em></span><Target size={17} className="choice-symbol"/>
                </label>)}
              </div>
              {ablationError && <div className="error-banner">{ablationError}</div>}
              <div className="launch-row"><div><b>{4 * ablationBenchmarks.length * ablationRuns} total runs</b><small>4 PSO variants × {ablationBenchmarks.length} benchmarks × {ablationRuns} seeds</small></div>
                <button className="primary-button launch-button" disabled={ablationStarting || !!isActive || !ablationBenchmarks.length || !ablationName.trim() || ablationParameterValue("inertia_end",ablationInertiaEnd) > ablationParameterValue("inertia_start",ablationInertiaStart) || ablationMaxEvals <= ablationParameterValue("population_size",ablationPopulationSize)}
                  onClick={startAblation}>{ablationStarting ? <RefreshCw size={16} className="spin"/> : <Play size={16}/>} {ablationStarting ? (locale === "fa" ? "در حال آغاز…" : "Starting…") : isActive ? (locale === "fa" ? "وظیفه دیگری در حال اجراست" : "Another job is running") : (locale === "fa" ? "اجرای مطالعه حذف مؤلفه" : "Run ablation study")}</button></div>
            </div>
            <aside className="ablation-side">
              <div className="panel ablation-variants">
                <small>ABLATION DESIGN</small><h3>Four PSO variants</h3>
                <div className="ablation-variant"><span>01</span><div><b>PSO — Baseline</b><small>All components enabled</small></div><span className="status-pill completed">CONTROL</span></div>
                <div className="ablation-variant"><span>02</span><div><b>PSO — No inertia</b><small>ω₀ = 0 and ω₁ = 0</small></div></div>
                <div className="ablation-variant"><span>03</span><div><b>PSO — No cognitive</b><small>c₁ = 0; removes personal-best attraction</small></div></div>
                <div className="ablation-variant"><span>04</span><div><b>PSO — No social</b><small>c₂ = 0; removes global-best attraction</small></div></div>
                <p>Each variant is a controlled parameterization of the same implemented global-best PSO, not a separate optimizer family.</p>
              </div>
              {job?.study_type === "pso_component_ablation" && <div className="panel live-panel">
                <div className="live-panel-top"><div><small>ABLATION EXECUTION</small><h3>{job.experiment_name}</h3></div><span className={`status-pill ${job.status}`}>{tr(job.status, locale)}</span></div>
                <div className="progress-number">{fmt(job.progress_percent,1)}<small>%</small></div>
                <div className="progress-track"><div className="progress-fill" style={{width:`${Math.min(100,job.progress_percent)}%`}}/></div>
                <div className="progress-caption"><span>{job.completed_runs} / {job.total_runs} {locale === "fa" ? "اجرا" : "runs"}</span><b>{tr(job.status, locale)}</b></div>
                <div className="metric-row"><span>Current variant</span><b>{job.current_algorithm || "—"}</b></div>
                <div className="metric-row"><span>Benchmark</span><b>{job.current_function || "—"}</b></div>
                <div className="metric-row"><span>Current NFE</span><b>{fmt(job.current_nfe,0)} / {fmt(job.max_evals,0)}</b></div>
                {job.status === "failed" && <div className="error-banner compact">{job.error}</div>}
                {job.status === "completed" && <>
                  <div className="success-banner"><CheckCircle2 size={15}/> Ablation study completed.</div>
                  <button className="primary-button" onClick={() => openJobAnalytics(job.job_id)}>Analyze ablation results <ChevronRight size={14}/></button>
                  <div className="download-list">{job.files.map(file => <a key={file} href={`${API}/experiments/jobs/${job.job_id}/files/${file}`}><Download size={14}/>{file}</a>)}</div>
                </>}
              </div>}
            </aside>
          </div>
          <div className="honesty-note"><CheckCircle2 size={17}/><span>This release implements component ablation for the current global-best PSO only. It does not claim generic ablation support for every algorithm. Component effects are conditional on the tested problem set, parameter values, seeds and evaluation budget.</span></div>
        </section>}

        {view === "Reports" && <section className="page-content">
          <div className="eyebrow">PUBLICATION / PROOFMARK / REPORT INTEGRITY</div>
          <div className="page-title-row">
            <div>
              <h1>Research <span>Report Studio</span></h1>
              <p className="lead">Generate a print-ready, visibly watermarked PDF from a completed experiment whose source manifest passes integrity verification.</p>
            </div>
            <button className="ghost-button" onClick={() => setView("Provenance")}><ShieldCheck size={15}/> Open Provenance Center</button>
          </div>
          <div className="provenance-intro panel">
            <div className="provenance-intro-icon"><FileText size={23}/></div>
            <div>
              <b>One report, a verifiable evidence package</b>
              <p>Each report includes a diagonal page watermark, report ID footer, QR proof payload, PDF SHA-256 sidecar and a separate report-folder manifest. The source experiment must pass its existing provenance check before report generation.</p>
            </div>
          </div>
          {reportError && <div className="error-banner">{reportError}</div>}
          {reportNotice && <div className="honesty-note"><CheckCircle2 size={16}/><span>{reportNotice}</span></div>}
          {reportsLoading && <div className="panel provenance-loading"><RefreshCw size={17} className="spin"/> Loading completed experiment archive…</div>}
          <div className="section-heading provenance-section-heading">
            <div><small>COMPLETED EXPERIMENTS</small><h3>Report archive</h3></div>
            <span>{reportRows.length} experiments available</span>
          </div>
          <div className="panel provenance-table-panel">
            {reportRows.length === 0 && !reportsLoading
              ? <div className="analytics-empty"><FileText size={26}/><b>No completed experiments available</b><p>Complete an experiment first. Its archived results can then be turned into a ProofMark report.</p><button className="primary-button" onClick={() => setView("Experiments")}>Open Experiment Studio</button></div>
              : <div className="table-wrap"><table>
                  <thead><tr><th>EXPERIMENT</th><th>TYPE</th><th>STATUS</th><th>REPORT ID</th><th>ARTIFACTS / ACTIONS</th></tr></thead>
                  <tbody>{reportRows.map(row => {
                    const jobId = row.job.job_id;
                    const verification = reportVerification[jobId];
                    const busy = reportBusyId === jobId;
                    return <tr key={jobId}>
                      <td><b>{row.job.experiment_name}</b><small className="provenance-job-id">{jobId}</small></td>
                      <td>{row.job.study_type || "standard"}</td>
                      <td>
                        <span className={`provenance-state ${verification ? (verification.integrity_valid ? "verified" : "failed") : row.integrity_valid === false ? "failed" : row.report_available ? "legacy" : "neutral"}`}>
                          {verification ? (verification.integrity_valid ? "INTEGRITY VERIFIED" : "INTEGRITY FAILED") : row.report_available ? "REPORT AVAILABLE" : "READY"}
                        </span>
                        {verification && <small className="provenance-issue">{tr(verification.status, locale)}</small>}
                      </td>
                      <td className="mono">{row.report_id || "Not generated"}</td>
                      <td>
                        <div className="report-actions">
                          <button className="ghost-button" disabled={busy} onClick={() => generateResearchReport(jobId)}>
                            {busy && !verification ? <RefreshCw size={13} className="spin"/> : <FileText size={13}/>}
                            {row.report_available ? "Regenerate" : "Generate PDF"}
                          </button>
                          {row.report_available && <>
                            <a className="provenance-download" href={`${API}/reports/jobs/${jobId}/files/report.pdf`}><Download size={13}/> PDF</a>
                            <a className="provenance-download" href={`${API}/reports/jobs/${jobId}/files/report.proof.json`}><FileCheck2 size={13}/> Proof</a>
                            <a className="provenance-download" href={`${API}/reports/jobs/${jobId}/files/report.qr.png`}><Download size={13}/> QR</a>
                            <button className="ghost-button" disabled={busy} onClick={() => verifyResearchReport(jobId)}><ShieldCheck size={13}/> Verify</button>
                          </>}
                        </div>
                        {row.pdf_sha256 && <small className="provenance-job-id">PDF SHA-256: {row.pdf_sha256.slice(0, 18)}…</small>}
                      </td>
                    </tr>;
                  })}</tbody>
                </table></div>}
          </div>
          <div className="honesty-note"><AlertTriangle size={16}/><span>Visible watermarks and embedded metadata are attribution aids, not unremovable anti-copying controls. The report proof and manifest detect changes only when compared with a trusted retained copy; a hash alone does not establish legal ownership. Optional Ed25519 signing is available through the command line.</span></div>
        </section>}

        {view === "Research Operations" && <ResearchOperationsCenter/>}
        {view === "Provenance" && <section className="page-content">
          <div className="eyebrow">OWNERSHIP / INTEGRITY / ARTIFACT LINEAGE</div>
          <div className="page-title-row"><div><h1>Provenance <span>Center</span></h1><p className="lead">Trace experiment artifacts to their recorded inputs and verify whether archived files have changed.</p></div><button className="ghost-button" onClick={() => setProvenanceRefresh(value => value + 1)}><RefreshCw size={15}/> Refresh verification</button></div>
          <div className="provenance-intro panel">
            <div className="provenance-intro-icon"><ShieldCheck size={23}/></div>
            <div><b>Integrity evidence for MORP research artifacts</b><p>Each new experiment stores SHA-256 file digests and a path-bound Merkle root. Verification detects changed, missing and unexpected files. A hash manifest alone does not identify its publisher; trusted Ed25519 signatures are an optional next step.</p></div>
          </div>
          {provenanceError && <div className="error-banner">{provenanceError}</div>}
          {provenanceLoading && <div className="panel provenance-loading"><RefreshCw size={17} className="spin"/> Computing project fingerprint and checking archived experiments…</div>}
          {projectProvenance && <>
            <div className="provenance-kpi-grid">
              <article className="provenance-kpi"><span><Fingerprint size={16}/> PROJECT FINGERPRINT</span><b>{projectProvenance.manifest.artifact.merkle_root.slice(0,16)}…</b><small>SHA-256 Merkle root · live source snapshot</small></article>
              <article className="provenance-kpi"><span><FileCheck2 size={16}/> FILES IN SNAPSHOT</span><b>{fmt(projectProvenance.manifest.artifact.file_count,0)}</b><small>{(projectProvenance.manifest.artifact.total_size_bytes / 1024).toFixed(1)} KB included · runtime folders excluded</small></article>
              <article className="provenance-kpi"><span><ClipboardCheck size={16}/> PROJECT IDENTITY</span><b>{projectProvenance.manifest.project.name}</b><small>{projectProvenance.manifest.project.author} · v{projectProvenance.manifest.project.version}</small></article>
            </div>
            <div className="panel provenance-detail-panel">
              <div className="section-heading"><div><small>LIVE SOURCE SNAPSHOT</small><h3>Project fingerprint</h3></div><span className="provenance-state neutral">NOT A SIGNED RELEASE</span></div>
              <div className="provenance-hash">{projectProvenance.manifest.artifact.merkle_root}</div>
              <div className="provenance-detail-grid"><div><small>Hash algorithm</small><b>{projectProvenance.manifest.artifact.hash_algorithm}</b></div><div><small>Manifest schema</small><b>{projectProvenance.manifest.schema_version}</b></div><div><small>License</small><b>{projectProvenance.manifest.project.license}</b></div><div><small>Snapshot generated</small><b>{new Date(projectProvenance.manifest.created_at_utc).toLocaleString()}</b></div></div>
              <p className="provenance-note">This fingerprint describes the files currently present in this local checkout. It is not a historical proof or publisher signature until a manifest is signed and its public key is independently trusted.</p>
            </div>
          </>}
          <div className="section-heading provenance-section-heading"><div><small>EXPERIMENT ARTIFACTS</small><h3>Verification history</h3></div><span>{provenanceJobs.length} completed experiments checked</span></div>
          <div className="panel provenance-table-panel">
            {provenanceJobs.length === 0 && !provenanceLoading ? <div className="analytics-empty"><ShieldCheck size={26}/><b>No completed experiments found</b><p>Run an experiment in v0.7.0. Its output folder will automatically receive a provenance manifest.</p><button className="primary-button" onClick={() => setView("Experiments")}>Open Experiment Studio</button></div> :
              <div className="table-wrap"><table><thead><tr><th>EXPERIMENT</th><th>TYPE</th><th>FILES</th><th>MERKLE ROOT</th><th>VERIFICATION</th><th>ARTIFACT</th></tr></thead><tbody>
                {provenanceJobs.map(row => {
                  const verification = row.verification;
                  const verified = verification.integrity_valid;
                  const legacy = verification.status === "legacy_untracked";
                  return <tr key={row.job.job_id}><td><b>{row.job.experiment_name}</b><small className="provenance-job-id">{row.job.job_id}</small></td><td>{row.job.study_type || "standard"}</td><td>{verification.files_checked || "—"}</td><td className="mono">{verification.merkle_root ? `${verification.merkle_root.slice(0,12)}…` : "—"}</td><td><span className={`provenance-state ${verified ? "verified" : legacy ? "legacy" : "failed"}`}>{verified ? "INTEGRITY VERIFIED" : legacy ? "LEGACY · NO MANIFEST" : "CHECK REQUIRED"}</span>{verification.changed_files.length > 0 && <small className="provenance-issue">{verification.changed_files.length} changed</small>}{verification.missing_files.length > 0 && <small className="provenance-issue">{verification.missing_files.length} missing</small>}</td><td><a className="provenance-download" href={`${API}/experiments/jobs/${row.job.job_id}/files/provenance.json`} onClick={event => { if (!verification.manifest_present) event.preventDefault(); }} aria-disabled={!verification.manifest_present}><Download size={13}/> Manifest</a></td></tr>;
                })}
              </tbody></table></div>}
          </div>
          <div className="honesty-note"><AlertTriangle size={16}/><span>Integrity verification confirms consistency with the stored manifest. It does not by itself prove who created the manifest. For publisher authentication, sign releases with an Ed25519 private key and verify against a public key obtained through a separate trusted channel.</span></div>
        </section>}


        {view === "Engineering" && <section className="page-content engineering-page">
          <div className="eyebrow">CONSTRAINED DESIGN / STRUCTURAL & MECHANICAL SYSTEMS</div>
          <div className="page-title-row">
            <div><h1>Engineering <span>Optimization Lab</span></h1>
              <p className="lead">Model constrained design problems, solve with MORP algorithms, inspect feasibility and explore Pareto trade-offs.</p></div>
            <span className="engineering-version">V0.10.0 · ENGINEERING</span>
          </div>

          {engineeringError && <div className="error-banner">{engineeringError}</div>}
          {engineeringNotice && <div className="success-banner"><CheckCircle2 size={15}/>{engineeringNotice}</div>}

          <div className="engineering-kpis">
            <article className="engineering-kpi"><small>EXECUTABLE PROBLEMS</small><b>{engineeringProblems.length}</b><span>Built-in + saved custom models</span></article>
            <article className="engineering-kpi"><small>CONSTRAINT SUPPORT</small><b>≤ ≥ =</b><span>Normalized violation reporting</span></article>
            <article className="engineering-kpi"><small>VARIABLE TYPES</small><b>4</b><span>Real · Integer · Binary · Discrete</span></article>
            <article className="engineering-kpi"><small>MULTIOBJECTIVE</small><b>NSGA-II</b><span>Feasibility-first Pareto search</span></article>
          </div>

          <div className="engineering-layout">
            <div className="engineering-main">
              <div className="panel">
                <div className="panel-heading"><div><span className="step">01</span><div><h3>Engineering problem library</h3><p>Select an executable design formulation.</p></div></div><span className="engineering-count">{engineeringProblems.length} MODELS</span></div>
                <div className="engineering-problem-grid">
                  {engineeringProblems.map(problem => <button key={problem.id}
                    className={`engineering-problem-card ${engineeringSelectedId === problem.id ? "selected" : ""}`}
                    onClick={() => { setEngineeringSelectedId(problem.id); setEngineeringResult(null); }}>
                    <span className="engineering-problem-top"><b>{problem.name}</b>{problem.custom && <i>CUSTOM</i>}</span>
                    <small>{tr(problem.category, locale)}</small>
                    <p>{tr(problem.summary, locale)}</p>
                    <span className="engineering-problem-meta">{problem.variable_count} VARIABLES · {problem.constraint_count} CONSTRAINTS</span>
                  </button>)}
                  {engineeringProblems.length === 0 && <div className="plot-empty">Loading engineering catalog…</div>}
                </div>
              </div>

              {(() => {
                const selected = engineeringProblems.find(problem => problem.id === engineeringSelectedId);
                if (!selected) return null;
                return <div className="panel engineering-detail">
                  <div className="panel-heading"><div><span className="step">02</span><div><h3>{selected.name}</h3><p>{tr(selected.description, locale)}</p></div></div><span className="engineering-count">{tr(selected.problem_type.replace("_", " "), locale).toUpperCase()}</span></div>
                  <div className="engineering-objective"><small>OBJECTIVE{selected.objectives.length > 1 ? "S" : ""}</small><b>{selected.objectives.join(" · ")}</b></div>
                  <div className="engineering-detail-grid">
                    <div><small>DESIGN VARIABLES</small><div className="engineering-variable-list">{selected.variables.map(variable => <div key={variable.name}><b>{variable.name}</b><span>{variable.lower} – {variable.upper} {variable.unit || ""}</span><i>{tr(variable.kind, locale)}{variable.step ? ` · ${locale === "fa" ? "گام" : "step"} ${variable.step}` : ""}</i></div>)}</div></div>
                    <div><small>CONSTRAINTS</small><div className="engineering-constraint-list">{selected.constraints.map(constraint => <div key={constraint.name}><b>{constraint.name}</b><span>{tr(constraint.description, locale)}</span><i>{tr(constraint.sense, locale)} · {locale === "fa" ? "مقیاس" : "scale"} {fmt(constraint.scale, 3)}</i></div>)}</div></div>
                  </div>
                  <p className="engineering-reference">FORMULATION NOTE · {selected.reference}</p>
                </div>;
              })()}

              <div className="panel">
                <div className="panel-heading"><div><span className="step">03</span><div><h3>Solver configuration</h3><p>Choose single-objective constrained search or Pareto exploration.</p></div></div></div>
                <div className="engineering-mode-tabs">
                  <button className={engineeringMode === "single" ? "active" : ""} onClick={() => setEngineeringMode("single")}>Constrained optimization</button>
                  <button className={engineeringMode === "pareto" ? "active" : ""} onClick={() => setEngineeringMode("pareto")}>Multiobjective · NSGA-II</button>
                </div>
                <div className="form-grid engineering-form-grid">
                  {engineeringMode === "single" && <label>Algorithm<select value={engineeringAlgorithm} onChange={event => setEngineeringAlgorithm(event.target.value)}>{algorithms.filter(item => !item.is_custom).map(item => <option key={item.id} value={item.id}>{item.display_name || item.name}</option>)}</select></label>}
                  <label>Random seed<input type="number" value={engineeringSeed} onChange={event => setEngineeringSeed(Number(event.target.value))}/></label>
                  <label>Maximum NFE<input type="number" min={1} max={2000000} value={engineeringMaxEvals} onChange={event => setEngineeringMaxEvals(Number(event.target.value))}/></label>
                  <label>Population size<input type="number" min={engineeringMode === "pareto" ? 4 : 2} value={engineeringPopulation} onChange={event => setEngineeringPopulation(Number(event.target.value))}/></label>
                  {engineeringMode === "single" && <>
                    <label>Constraint handling<select value={engineeringPenaltyMethod} onChange={event => setEngineeringPenaltyMethod(event.target.value)}><option value="adaptive">Adaptive penalty</option><option value="static">Static penalty</option><option value="death">Death penalty</option></select></label>
                    <label>Penalty factor<input type="number" min={0.0001} value={engineeringPenaltyFactor} onChange={event => setEngineeringPenaltyFactor(Number(event.target.value))}/></label>
                  </>}
                </div>
                {engineeringMode === "pareto" && (engineeringProblems.find(p => p.id === engineeringSelectedId)?.objectives.length || 0) < 2 &&
                  <p className="engineering-warning"><AlertTriangle size={14}/> This model currently exposes one objective. Select Welded Beam or create a custom problem with at least two objectives to run NSGA-II.</p>}
                <div className="launch-row engineering-launch"><div><b>{engineeringMode === "pareto" ? "Launch NSGA-II Pareto search" : "Launch engineering optimization"}</b><small>Results are re-evaluated against the original constraints and archived with a provenance manifest.</small></div>
                  <button className="primary-button launch-button" disabled={engineeringBusy || !engineeringSelectedId || (engineeringMode === "pareto" && (engineeringProblems.find(p => p.id === engineeringSelectedId)?.objectives.length || 0) < 2)} onClick={runEngineering}>{engineeringBusy ? <><RefreshCw size={14} className="spin"/> Running…</> : <><Play size={14}/> Run design search</>}</button>
                </div>
              </div>

              {engineeringResult && <div className="panel engineering-result">
                <div className="panel-heading"><div><span className="step">04</span><div><h3>Optimization result</h3><p>{engineeringResult.problem_name} · seed {engineeringResult.seed} · {engineeringResult.nfe} objective evaluations</p></div></div>
                  {engineeringResult.pareto_front ? <span className={`engineering-feasibility ${engineeringResult.feasible_front_available ? "feasible" : "infeasible"}`}>{engineeringResult.feasible_front_available ? "FEASIBLE FRONT" : "NO FEASIBLE FRONT"}</span> :
                    <span className={`engineering-feasibility ${engineeringResult.feasible ? "feasible" : "infeasible"}`}>{engineeringResult.feasible ? "FEASIBLE DESIGN" : "INFEASIBLE DESIGN"}</span>}
                </div>
                {!engineeringResult.pareto_front && <>
                  <div className="engineering-result-metrics">
                    <div><small>OBJECTIVE</small><b>{fmt(engineeringResult.objective, 8)}</b></div>
                    <div><small>NORMALIZED VIOLATION</small><b>{fmt(engineeringResult.total_violation, 8)}</b></div>
                    <div><small>RUNTIME</small><b>{fmt(engineeringResult.runtime_seconds, 4)} s</b></div>
                    <div><small>ALGORITHM</small><b>{engineeringResult.algorithm}</b></div>
                  </div>
                  <div className="engineering-detail-grid">
                    <div><small>DESIGN VARIABLES</small><div className="engineering-variable-list">{Object.entries(engineeringResult.decision_variables || {}).map(([name,value]) => <div key={name}><b>{name}</b><span>{fmt(value, 8)}</span></div>)}</div></div>
                    <div><small>CONSTRAINT AUDIT · RAW g(x)</small><div className="engineering-constraint-list">{Object.entries(engineeringResult.constraint_values || {}).map(([name,value]) => <div key={name}><b>{name}</b><span>{fmt(value, 8)}</span><i>{(engineeringResult.normalized_violations?.[name] || 0) <= 1e-12 ? "SATISFIED" : `VIOLATION ${fmt(engineeringResult.normalized_violations?.[name], 6)}`}</i></div>)}</div></div>
                  </div>
                </>}
                {engineeringResult.pareto_front && <div className="engineering-pareto">
                  <div className="engineering-pareto-plot">
                    {(() => {
                      const points = engineeringResult.pareto_front || [];
                      const names = Object.keys(points[0]?.objectives || {});
                      if (!points.length || names.length < 2) return <div className="plot-empty">No Pareto points were returned.</div>;
                      const xs = points.map(point => point.objectives[names[0]]);
                      const ys = points.map(point => point.objectives[names[1]]);
                      const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
                      const x = (value: number) => 38 + ((value - minX) / Math.max(1e-12, maxX - minX)) * 500;
                      const y = (value: number) => 220 - ((value - minY) / Math.max(1e-12, maxY - minY)) * 185;
                      return <><svg viewBox="0 0 570 260" role="img" aria-label="Engineering Pareto front">
                        <line x1="38" y1="220" x2="548" y2="220" stroke="#718a9d"/><line x1="38" y1="20" x2="38" y2="220" stroke="#718a9d"/>
                        {points.map((point,index) => <circle key={index} cx={x(point.objectives[names[0]])} cy={y(point.objectives[names[1]])} r="5" fill={point.feasible ? "#71ddc8" : "#e5a56d"} stroke="#0a1522" strokeWidth="1.5"/>)}
                        <text x="290" y="250" fill="#9bb2c4" fontSize="10" textAnchor="middle">{names[0]}</text>
                        <text x="10" y="15" fill="#9bb2c4" fontSize="10">{names[1]}</text>
                      </svg><div className="engineering-axis-note">{names[0]} (x) · {names[1]} (y) · {points.length} non-dominated designs</div></>;
                    })()}
                  </div>
                  <div className="table-wrap"><table><thead><tr><th>DESIGN</th><th>OBJECTIVES</th><th>FEASIBILITY</th><th>VIOLATION</th></tr></thead><tbody>
                    {(engineeringResult.pareto_front || []).slice(0, 20).map((point,index) => <tr key={index}><td>#{index+1}</td><td>{Object.entries(point.objectives).map(([name,value]) => `${name}: ${fmt(value,5)}`).join(" · ")}</td><td>{point.feasible ? "Feasible" : "Infeasible"}</td><td>{fmt(point.total_violation,6)}</td></tr>)}
                  </tbody></table></div>
                </div>}
                <p className="engineering-scientific-note"><AlertTriangle size={14}/>{engineeringResult.scientific_note}</p>
                {engineeringResult.artifact_id && <small className="engineering-reference">ARCHIVED ARTIFACT · {engineeringResult.artifact_id}</small>}
              </div>}
            </div>

            <aside className="engineering-side">
              <div className="panel engineering-principles">
                <div className="panel-heading"><div><span className="mini-icon"><ShieldCheck size={16}/></span><div><h3>Constraint protocol</h3><p>How feasibility is assessed.</p></div></div></div>
                <ul><li>Raw constraint values are preserved.</li><li>Violations are normalized by declared scales.</li><li>Discrete variables are repaired to valid grid points.</li><li>Final feasibility is rechecked using original equations.</li></ul>
                <p>Penalty search is heuristic. A feasible result is not proof of global optimality.</p>
              </div>
              <div className="panel engineering-principles">
                <div className="panel-heading"><div><span className="mini-icon"><Network size={16}/></span><div><h3>Mixed-variable support</h3><p>Design-space types.</p></div></div></div>
                <div className="engineering-type-list"><span>REAL <b>Continuous sizing</b></span><span>INTEGER <b>Counts and teeth</b></span><span>DISCRETE <b>Manufacturing increments</b></span><span>BINARY <b>On / off decisions</b></span></div>
              </div>
              <div className="panel engineering-principles">
                <div className="panel-heading"><div><span className="mini-icon"><Code2 size={16}/></span><div><h3>Custom problem builder</h3><p>Safe mathematical expressions.</p></div></div></div>
                <textarea className="engineering-json" value={engineeringCustomJson} onChange={event => setEngineeringCustomJson(event.target.value)} spellCheck={false}/>
                <button className="ghost-button engineering-save-custom" disabled={engineeringCustomBusy} onClick={createEngineeringCustomProblem}>{engineeringCustomBusy ? "Saving…" : <><Save size={13}/> Validate & save custom model</>}</button>
                <small className="engineering-custom-note">Expressions allow arithmetic, powers and approved math functions only. No Python statements, imports or arbitrary code.</small>
              </div>
            </aside>
          </div>
        </section>}


        {view === "Research Lab" && <section className="page-content research-lab-page">
          <div className="eyebrow">EXPERIMENTAL DESIGN / PARAMETER SCIENCE / REPRODUCIBILITY</div>
          <div className="page-title-row">
            <div><h1>Advanced <span>Experimental Research</span></h1>
              <p className="lead">Study parameter effects, interactions, configuration quality and seed-to-seed stability with reproducible checkpoints.</p></div>
            <span className="engineering-version">V0.11.0 · RESEARCH</span>
          </div>

          <div className="research-capability-grid">
            <article><span><Activity size={17}/></span><b>Sensitivity</b><small>One-factor parameter response</small></article>
            <article><span><Target size={17}/></span><b>Auto tuning</b><small>Bounded candidate search</small></article>
            <article><span><GitCompare size={17}/></span><b>Interactions</b><small>Two-factor factorial design</small></article>
            <article><span><Layers size={17}/></span><b>General ablation</b><small>Controlled configuration variants</small></article>
            <article><span><Gauge size={17}/></span><b>Robustness</b><small>Seed stability and uncertainty</small></article>
          </div>

          {researchError && <div className="error-banner">{researchError}</div>}

          <div className="research-layout">
            <div className="research-config-column">
              <div className="panel research-config-panel">
                <div className="panel-heading"><div><span className="step">01</span><div><h3>Study protocol</h3><p>Keep the benchmark, budget and seed policy fixed across configurations.</p></div></div><Microscope size={18}/></div>
                <div className="form-grid research-form-grid">
                  <label>Study design<select value={researchStudyType} onChange={event => {
                    const value = event.target.value as ResearchStudyType;
                    setResearchStudyType(value);
                    setResearchSpecJson(researchSpecTemplates[value]);
                    setResearchResult(null);
                  }}>
                    <option value="sensitivity">Parameter sensitivity</option>
                    <option value="tuning">Automatic parameter tuning</option>
                    <option value="interaction">Parameter interaction · 2-factor</option>
                    <option value="ablation">General configuration ablation</option>
                    <option value="robustness">Robustness across random seeds</option>
                  </select></label>
                  <label>Algorithm<select value={researchAlgorithm} onChange={event => setResearchAlgorithm(event.target.value)}>
                    {algorithms.filter(item => !item.is_custom).map(item => <option key={item.id} value={item.id}>{item.display_name || item.name}</option>)}
                  </select></label>
                  <label>Benchmark<select value={researchBenchmark} onChange={event => setResearchBenchmark(event.target.value)}>
                    {benchmarks.map(item => <option key={item.name} value={item.name}>{item.name}</option>)}
                  </select></label>
                  <label>Dimension<input type="number" min={2} max={10000} value={researchDimension} onChange={event => setResearchDimension(Number(event.target.value))}/></label>
                  <label>Objective evaluation budget<input type="number" min={4} max={2000000} value={researchMaxEvals} onChange={event => setResearchMaxEvals(Number(event.target.value))}/></label>
                  <label>Population size<input type="number" min={2} max={5000} value={researchPopulation} onChange={event => setResearchPopulation(Number(event.target.value))}/></label>
                  <label>Independent runs per configuration<input type="number" min={2} max={200} value={researchRuns} onChange={event => setResearchRuns(Number(event.target.value))}/></label>
                  <label>Base random seed<input type="number" value={researchSeed} onChange={event => setResearchSeed(Number(event.target.value))}/></label>
                  <label>Parallel workers<input type="number" min={1} max={16} value={researchWorkers} onChange={event => setResearchWorkers(Number(event.target.value))}/></label>
                </div>
                <div className="research-spec-heading"><div><b>Study-specific design</b><small>JSON values for parameters, candidate space, interaction grid or ablation variants.</small></div>
                  <button className="text-button" onClick={() => setResearchSpecJson(researchSpecTemplates[researchStudyType])}>Reset example</button></div>
                <textarea className="research-spec-editor" value={researchSpecJson} onChange={event => setResearchSpecJson(event.target.value)} spellCheck={false}/>
                <div className="research-protocol-note"><ShieldCheck size={15}/><span>Compared configurations share the same seed sequence. Each completed task is checkpointed atomically; interrupted studies can be resumed with their study ID.</span></div>
                <div className="launch-row research-launch">
                  <div><b>{locale === "fa" ? `اجرای مطالعه ${tr(researchStudyType.replace("_", " "), locale)}` : `Run ${researchStudyType.replace("_"," ")} study`}</b><small>{locale === "fa" ? "نتایج شامل میانگین، میانه، انحراف معیار، بازه بوت‌استرپ ۹۵٪ و در صورت کاربرد، شاخص‌های اندازه اثر است." : "Results include mean, median, standard deviation, 95% bootstrap interval and effect-size diagnostics where applicable."}</small></div>
                  <button className="primary-button launch-button" disabled={researchBusy || !algorithms.length || !benchmarks.length} onClick={runResearchStudy}>
                    {researchBusy ? <><RefreshCw size={14} className="spin"/> {locale === "fa" ? "مطالعه در حال اجراست…" : "Running study…"}</> : <><Play size={14}/> {locale === "fa" ? "اجرای مطالعه پژوهشی" : "Run research study"}</>}
                  </button>
                </div>
              </div>

              <div className="panel research-resume-panel">
                <div><b>Resume an interrupted study</b><small>Enter the saved 12-character study ID to continue from its last completed checkpoint.</small></div>
                <div className="research-resume-controls"><input value={researchResumeId} onChange={event => setResearchResumeId(event.target.value)} placeholder="12-character study ID" maxLength={12}/>
                  <button className="ghost-button" disabled={researchBusy || researchResumeId.length !== 12} onClick={resumeResearchStudy}><RefreshCw size={13}/> Resume</button></div>
              </div>
            </div>

            <aside className="research-side-column">
              <div className="panel research-side-card">
                <div className="panel-heading"><div><span className="mini-icon"><Sigma size={16}/></span><div><h3>Statistical evidence</h3><p>Uncertainty is visible, not hidden.</p></div></div></div>
                <ul><li>Percentile bootstrap confidence intervals for mean fitness.</li><li>Paired Cohen's dz and Hedges' gz for ablation effects.</li><li>Wilcoxon signed-rank p-values and rank-biserial effects.</li><li>Seed dispersion, quantiles and coefficient of variation.</li></ul>
              </div>
              <div className="panel research-side-card">
                <div className="panel-heading"><div><span className="mini-icon"><Workflow size={16}/></span><div><h3>Reproducibility controls</h3><p>Run-level research traceability.</p></div></div></div>
                <div className="research-side-metrics"><span>COMMON SEEDS <b>ON</b></span><span>CHECKPOINTS <b>ATOMIC</b></span><span>PARALLELISM <b>1–16</b></span><span>ARCHIVE <b>SHA-256</b></span></div>
                <p>Wall-clock timing may vary with machine load. Objective values remain deterministic for a fixed algorithm, problem and seed.</p>
              </div>
            </aside>
          </div>

          {researchResult && <div className="panel research-results-panel">
            <div className="panel-heading"><div><span className="step">02</span><div><h3>Research findings</h3><p>{researchResult.algorithm} · {researchResult.benchmark} · {researchResult.task_count} completed runs</p></div></div><span className="engineering-feasibility feasible">CHECKPOINT COMPLETE</span></div>
            <div className="research-result-kpis">
              <div><small>CONFIGURATIONS</small><b>{researchResult.variant_count}</b></div>
              <div><small>COMPLETED TASKS</small><b>{researchResult.task_count}</b></div>
              <div><small>RUNS / CONFIGURATION</small><b>{researchResult.protocol.runs_per_variant}</b></div>
              <div><small>PARALLEL WORKERS</small><b>{researchResult.protocol.workers}</b></div>
            </div>
            <div className="research-study-id"><span>STUDY ID · {researchStudyId}</span><button className="text-button" onClick={() => navigator.clipboard?.writeText(researchStudyId)}><Copy size={12}/> Copy ID</button></div>
            {researchResult.study_type === "tuning" && <div className="research-best-config"><small>BEST CONFIGURATION FOUND · CONFIRM ON FRESH SEEDS</small><b>{JSON.stringify(researchResult.analysis.best_configuration)}</b><span>Mean fitness: {fmt(researchResult.analysis.best_mean_fitness,8)}</span></div>}
            {researchResult.study_type === "robustness" && <div className="research-best-config"><small>ROBUSTNESS SUMMARY</small><b>Q10 {fmt(researchResult.analysis.q10_fitness,7)} · Q90 {fmt(researchResult.analysis.q90_fitness,7)}</b><span>Coefficient of variation: {fmt(researchResult.analysis.coefficient_of_variation,5)}</span></div>}
            <div className="table-wrap research-results-table"><table><thead><tr><th>CONFIGURATION</th><th>PARAMETERS</th><th>MEAN FITNESS</th><th>SD</th><th>95% CI</th><th>SUCCESS</th></tr></thead>
              <tbody>{researchResult.groups.map(group => <tr key={group.variant_id}><td><b>{group.label}</b></td><td className="mono">{JSON.stringify(group.parameters)}</td><td className="mono">{fmt(group.mean_fitness,8)}</td><td className="mono">{fmt(group.std_fitness,6)}</td><td className="mono">[{fmt(group.mean_ci.lower,7)}, {fmt(group.mean_ci.upper,7)}]</td><td>{group.success_count}/{group.runs}</td></tr>)}</tbody></table></div>
            {researchResult.analysis.paired_effects && <div className="research-effect-list"><h4>Paired ablation effects · baseline minus variant</h4>
              {researchResult.analysis.paired_effects.map((effect: any) => <div key={effect.variant_id}><b>{effect.variant_id}</b><span>Δ {fmt(effect.mean_difference_a_minus_b,7)}</span><span>Hedges gz {fmt(effect.hedges_gz,4)}</span><span>Wilcoxon p {fmt(effect.wilcoxon_p_value,5)}</span></div>)}
            </div>}
            {researchResult.analysis.spearman_rho_parameter_vs_mean_fitness != null && <p className="research-analysis-note">Spearman ρ ({researchResult.analysis.parameter} vs mean fitness): <b>{fmt(researchResult.analysis.spearman_rho_parameter_vs_mean_fitness,4)}</b>. {researchResult.analysis.interpretation}</p>}
            {researchResult.analysis.difference_in_differences_2x2 != null && <p className="research-analysis-note">2×2 difference-in-differences interaction contrast: <b>{fmt(researchResult.analysis.difference_in_differences_2x2,7)}</b>.</p>}
            <div className="research-cautions"><b>Interpretation cautions</b><ul>{researchResult.scientific_cautions.map((note,index) => <li key={index}>{note}</li>)}</ul></div>
          </div>}
        </section>}

        {view === "Algorithm Studio" && <AlgorithmStudio locale={locale}/>}

        {view === "Statistics" && <section className="page-content"><div className="eyebrow">ANALYSIS / NON-PARAMETRIC METHODS</div><h1>Statistical <span>Lab</span></h1><p className="lead">Non-parametric tests and multiple-comparison procedures for paired optimization experiments.</p><div className="catalog-grid"><article className="catalog-card"><div className="module-icon"><Sigma size={19}/></div><h3>Paired Wilcoxon</h3><p>Paired samples are matched by seed within each benchmark. The analysis reports a signed rank-biserial effect size.</p></article><article className="catalog-card"><div className="module-icon"><BarChart3 size={19}/></div><h3>Friedman test</h3><p>Three or more related algorithms are compared across common seed blocks within each benchmark.</p></article><article className="catalog-card"><div className="module-icon"><Layers size={19}/></div><h3>Holm correction</h3><p>Family-wise multiplicity adjustment is applied to pairwise Wilcoxon p-values within each benchmark.</p></article></div><div className="honesty-note"><CheckCircle2 size={17}/> Statistical tests are run only when the archived experiment contains sufficient paired data. Friedman uses seeds common to every treatment. Tests are not pooled across benchmarks with different objective scales.</div></section>}

        <footer className="footer"><span>© 2026 {meta.author} · MORP v{meta.version}</span><span>LOCAL INSTANCE · RESEARCH SOFTWARE</span></footer>
      </main>
    </div>
  );
  return localizeNode(appContent, locale) as JSX.Element;
}
