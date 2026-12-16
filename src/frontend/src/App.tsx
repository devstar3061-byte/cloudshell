import { useEffect, useMemo, useState } from 'react'
import ReactFlow, { Background, Controls, MiniMap, Node, Edge } from 'reactflow'
import 'reactflow/dist/style.css'
import {
  Activity,
  BellRing,
  Bot,
  CalendarClock,
  CheckCircle2,
  Cpu,
  Download,
  FileSpreadsheet,
  FlaskConical,
  GitBranch,
  Layers,
  LayoutDashboard,
  Play,
  ShieldCheck,
  Sparkles,
  Upload,
  AlertTriangle,
  Wrench,
} from 'lucide-react'
import type { AnalyzeResponse, CoherenceStatus, ExecutionResponse, SkillInfo, WorkflowNodeData } from './types'

type TabId =
  | 'dashboard'
  | 'builder'
  | 'agents'
  | 'workflow'
  | 'testing'
  | 'execution'
  | 'skills'
  | 'coherence'

const TABS: { id: TabId; label: string; icon: typeof LayoutDashboard }[] = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'builder', label: 'Automation Builder', icon: Sparkles },
  { id: 'agents', label: 'Agent Workspace', icon: Bot },
  { id: 'workflow', label: 'Workflow Designer', icon: GitBranch },
  { id: 'testing', label: 'Testing Lab', icon: FlaskConical },
  { id: 'execution', label: 'Execution Center', icon: ShieldCheck },
  { id: 'skills', label: 'Skills Library', icon: Layers },
  { id: 'coherence', label: 'Coherence Guardian', icon: BellRing },
]

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>('dashboard')
  const [dashboard, setDashboard] = useState<any>(null)
  const [skills, setSkills] = useState<SkillInfo[]>([])
  const [prompt, setPrompt] = useState(
    'Necesito combinar varios Excel, eliminar registros duplicados usando record_id, comprobar que los campos obligatorios están completos y generar un informe con los errores encontrados.'
  )
  const [uploadedFiles, setUploadedFiles] = useState<{ name: string; path: string }[]>([])
  const [useExample, setUseExample] = useState<boolean>(true)
  const [loadingAnalyze, setLoadingAnalyze] = useState(false)
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null)
  const [approved, setApproved] = useState(false)
  const [loadingExec, setLoadingExec] = useState(false)
  const [execution, setExecution] = useState<ExecutionResponse | null>(null)
  const [selectedNode, setSelectedNode] = useState<WorkflowNodeData | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const [coherence, setCoherence] = useState<CoherenceStatus | null>(null)
  const [loadingCoherence, setLoadingCoherence] = useState(false)

  const refreshData = () => {
    fetch('/api/dashboard')
      .then((r) => r.json())
      .then(setDashboard)
      .catch(() => {})
    fetch('/api/skills')
      .then((r) => r.json())
      .then((d) => setSkills(d.skills || []))
      .catch(() => {})
    fetch('/api/coherence/status')
      .then((r) => r.json())
      .then(setCoherence)
      .catch(() => {})
  }

  const handleRunCoherence = async () => {
    setLoadingCoherence(true)
    setErrorMsg(null)
    try {
      const res = await fetch('/api/coherence/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ apply_safe_fixes: true, trigger: 'manual' }),
      })
      if (!res.ok) throw new Error('Error al ejecutar la auditoría de coherencia')
      refreshData()
    } catch (e: any) {
      setErrorMsg(e.message)
    } finally {
      setLoadingCoherence(false)
    }
  }

  const handleResolveAlert = async (alertId: string, decision: 'aprobar_correccion' | 'descartar') => {
    const res = await fetch(`/api/coherence/alerts/${alertId}/resolve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision }),
    })
    if (res.ok) refreshData()
  }

  useEffect(() => {
    refreshData()
  }, [])

  const handleFileUpload = async (files: FileList | null) => {
    if (!files || files.length === 0) return
    setErrorMsg(null)
    const form = new FormData()
    Array.from(files).forEach((f) => form.append('files', f))
    const res = await fetch('/api/upload', { method: 'POST', body: form })
    if (!res.ok) {
      const err = await res.json()
      setErrorMsg(err.detail || 'Error al subir archivos')
      return
    }
    const data = await res.json()
    setUploadedFiles(data.uploaded)
    setUseExample(false)
  }

  const handleAnalyze = async () => {
    setLoadingAnalyze(true)
    setErrorMsg(null)
    setApproved(false)
    setExecution(null)
    try {
      const res = await fetch('/api/automations/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt,
          file_paths: uploadedFiles.map((f) => f.path),
          use_example: useExample ? 'excel-consolidation' : null,
        }),
      })
      if (!res.ok) throw new Error('Error al analizar la automatización')
      const data: AnalyzeResponse = await res.json()
      setAnalysis(data)
      setSelectedNode(data.workflow.nodes[0] || null)
      setActiveTab('agents')
      refreshData()
    } catch (e: any) {
      setErrorMsg(e.message)
    } finally {
      setLoadingAnalyze(false)
    }
  }

  const handleApprove = async () => {
    if (!analysis) return
    const res = await fetch(`/api/automations/${analysis.automation_id}/approve`, {
      method: 'POST',
    })
    if (res.ok) {
      setApproved(true)
      refreshData()
    }
  }

  const handleExecute = async () => {
    if (!analysis) return
    setLoadingExec(true)
    setErrorMsg(null)
    try {
      const res = await fetch(`/api/automations/${analysis.automation_id}/execute`, {
        method: 'POST',
      })
      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Error en la ejecución')
      }
      const data: ExecutionResponse = await res.json()
      setExecution(data)
      refreshData()
    } catch (e: any) {
      setErrorMsg(e.message)
    } finally {
      setLoadingExec(false)
    }
  }

  const rfNodes: Node[] = useMemo(() => {
    if (!analysis) return []
    return analysis.workflow.nodes.map((n) => ({
      id: n.id,
      position: n.position,
      data: {
        label: (
          <div className="text-left">
            <div className="text-[10px] uppercase tracking-wider text-cyan-400 font-semibold">
              {n.skill || n.type}
            </div>
            <div className="text-xs font-medium text-slate-100">{n.name}</div>
          </div>
        ),
      },
      style: {
        background: '#0f172a',
        border: '1px solid #38bdf8',
        borderRadius: 12,
        padding: 10,
        width: 195,
      },
    }))
  }, [analysis])

  const rfEdges: Edge[] = useMemo(() => {
    if (!analysis) return []
    return analysis.workflow.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      animated: true,
      style: { stroke: '#38bdf8' },
    }))
  }, [analysis])

  const latestAgentEvents = useMemo(() => {
    if (!analysis) return []
    const map = new Map<string, (typeof analysis.events)[0]>()
    analysis.events.forEach((ev) => map.set(ev.agent_name, ev))
    return Array.from(map.values())
  }, [analysis])

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex">
      {/* Sidebar */}
      <aside className="w-64 border-r border-slate-800/80 bg-slate-900/50 p-4 flex flex-col">
        <div className="flex items-center gap-3 px-2 py-3 mb-6">
          <div className="p-2 rounded-xl bg-cyan-500/15 border border-cyan-400/30 text-cyan-400">
            <Cpu className="w-6 h-6" />
          </div>
          <div>
            <div className="font-bold tracking-tight text-white">FLOWFORGE AI</div>
            <div className="text-[11px] text-slate-400">Fábrica Agéntica · GCP</div>
          </div>
        </div>

        <nav className="space-y-1 flex-1">
          {TABS.map((t) => {
            const Icon = t.icon
            const active = activeTab === t.id
            return (
              <button
                key={t.id}
                onClick={() => setActiveTab(t.id)}
                className={`w-full flex items-center justify-between gap-2 px-3 py-2.5 rounded-xl text-sm transition ${
                  active
                    ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 font-medium'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                }`}
              >
                <span className="flex items-center gap-3">
                  <Icon className="w-4 h-4" />
                  <span>{t.label}</span>
                </span>
                {t.id === 'coherence' && (coherence?.pending_alerts_count ?? 0) > 0 && (
                  <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/40">
                    {coherence?.pending_alerts_count}
                  </span>
                )}
              </button>
            )
          })}
        </nav>

        <div className="mt-4 p-3 rounded-xl bg-slate-950/70 border border-slate-800 text-xs text-slate-400">
          <div>Proyecto: <span className="text-slate-200 font-mono">telefonica26mad-306</span></div>
          <div>Región: <span className="text-slate-200 font-mono">europe-west1</span></div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8 overflow-y-auto">
        {errorMsg && (
          <div className="mb-6 p-4 rounded-xl bg-amber-500/10 border border-amber-500/40 text-amber-300 text-sm flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {activeTab === 'dashboard' && (
          <div className="space-y-6">
            <div>
              <h1 className="text-2xl font-semibold">Panel de Control</h1>
              <p className="text-sm text-slate-400">Métricas reales procedentes de SQLite y del catálogo de skills.</p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800">
                <div className="text-xs text-slate-400">Automatizaciones</div>
                <div className="text-3xl font-bold mt-1">{dashboard?.metrics?.total_automations ?? 0}</div>
              </div>
              <div className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800">
                <div className="text-xs text-slate-400">Ejecuciones</div>
                <div className="text-3xl font-bold mt-1">{dashboard?.metrics?.total_executions ?? 0}</div>
              </div>
              <div className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800">
                <div className="text-xs text-slate-400">Skills Reutilizables</div>
                <div className="text-3xl font-bold mt-1 text-cyan-400">{dashboard?.metrics?.approved_skills ?? 0}</div>
              </div>
              <div className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800">
                <div className="text-xs text-slate-400">Pruebas Superadas</div>
                <div className="text-3xl font-bold mt-1 text-emerald-400">
                  {analysis ? `${analysis.testing.superadas}/${analysis.testing.total_pruebas}` : '—'}
                </div>
              </div>
            </div>
            <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800">
              <h2 className="font-semibold mb-3">Automatizaciones Recientes</h2>
              {dashboard?.automations?.length ? (
                <div className="space-y-2">
                  {dashboard.automations.map((a: any) => (
                    <div key={a.id} className="flex items-center justify-between p-3 rounded-xl bg-slate-950/60 border border-slate-800/70 text-sm">
                      <div>
                        <div className="font-medium text-slate-200">{a.name}</div>
                        <div className="text-xs text-slate-500 font-mono">{a.id}</div>
                      </div>
                      <span className="px-2.5 py-1 rounded-full text-xs bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">
                        {a.status}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">Aún no hay automatizaciones. Ve a Automation Builder para crear la primera.</p>
              )}
            </div>
          </div>
        )}

        {activeTab === 'builder' && (
          <div className="space-y-6 max-w-4xl">
            <div>
              <h1 className="text-2xl font-semibold">Automation Builder</h1>
              <p className="text-sm text-slate-400">Describe tu proceso y adjunta archivos o usa el dataset sintético de ejemplo.</p>
            </div>
            <div className="p-6 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-5">
              <div>
                <label className="block text-xs font-medium text-slate-400 uppercase mb-2">
                  Instrucción en lenguaje natural
                </label>
                <textarea
                  rows={4}
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  className="w-full rounded-xl bg-slate-950 border border-slate-800 p-3 text-sm text-slate-100 focus:outline-none focus:border-cyan-500"
                />
              </div>

              <div className="flex flex-wrap items-center gap-4">
                <label className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 cursor-pointer text-sm">
                  <Upload className="w-4 h-4 text-cyan-400" />
                  <span>Subir archivos (.xlsx, .csv)</span>
                  <input type="file" multiple className="hidden" onChange={(e) => handleFileUpload(e.target.files)} />
                </label>

                <button
                  onClick={() => setUseExample(true)}
                  className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm border ${
                    useExample
                      ? 'bg-cyan-500/15 border-cyan-500/40 text-cyan-300'
                      : 'bg-slate-950 border-slate-800 text-slate-400'
                  }`}
                >
                  <FileSpreadsheet className="w-4 h-4" />
                  <span>Usar ejemplo: 3 Excels sintéticos (Norte, Centro, Sur)</span>
                </button>
              </div>

              {uploadedFiles.length > 0 && !useExample && (
                <div className="text-xs text-slate-300">
                  Archivos subidos: {uploadedFiles.map((f) => f.name).join(', ')}
                </div>
              )}

              <button
                onClick={handleAnalyze}
                disabled={loadingAnalyze}
                className="px-6 py-3 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm flex items-center gap-2 disabled:opacity-50"
              >
                <Sparkles className="w-4 h-4" />
                <span>{loadingAnalyze ? 'Orquestando agentes (/teamwork)...' : 'Iniciar Análisis Multiagente'}</span>
              </button>
            </div>
          </div>
        )}

        {activeTab === 'agents' && (
          <div className="space-y-6">
            <div>
              <h1 className="text-2xl font-semibold">Agent Workspace</h1>
              <p className="text-sm text-slate-400">Colaboración real de los 5 agentes especializados (/teamwork).</p>
            </div>
            {latestAgentEvents.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {latestAgentEvents.map((ev) => (
                  <div key={ev.agent_name} className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2 font-semibold text-white">
                        <Activity className="w-4 h-4 text-cyan-400" />
                        <span>{ev.agent_name}</span>
                      </div>
                      <span className="px-2.5 py-0.5 rounded-full text-xs bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                        {ev.status}
                      </span>
                    </div>
                    <div className="text-sm text-slate-300">{ev.activity}</div>
                    {ev.result && <div className="text-xs text-cyan-300 bg-cyan-500/10 p-2.5 rounded-lg">{ev.result}</div>}
                    <div className="text-[11px] text-slate-500 font-mono">Duración: {ev.duration_ms} ms</div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-400">Ejecuta un análisis en Automation Builder para ver los agentes en acción.</p>
            )}
          </div>
        )}

        {activeTab === 'workflow' && (
          <div className="space-y-4">
            <div>
              <h1 className="text-2xl font-semibold">Workflow Designer</h1>
              <p className="text-sm text-slate-400">Haz clic en cualquier nodo para inspeccionar sus entradas, salidas y skill asociada.</p>
            </div>
            {analysis ? (
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
                <div className="lg:col-span-2 h-[460px] rounded-2xl border border-slate-800 bg-slate-900/50 overflow-hidden">
                  <ReactFlow
                    nodes={rfNodes}
                    edges={rfEdges}
                    fitView
                    onNodeClick={(_, node) => {
                      const found = analysis.workflow.nodes.find((n) => n.id === node.id) || null
                      setSelectedNode(found)
                    }}
                  >
                    <Background color="#1e293b" gap={16} />
                    <Controls />
                    <MiniMap />
                  </ReactFlow>
                </div>
                <div className="p-5 rounded-2xl border border-slate-800 bg-slate-900/70 space-y-3">
                  <h3 className="font-semibold text-cyan-300">Inspector de Nodo</h3>
                  {selectedNode ? (
                    <div className="space-y-2 text-sm">
                      <div><span className="text-slate-400">Nombre:</span> {selectedNode.name}</div>
                      <div><span className="text-slate-400">Tipo:</span> {selectedNode.type}</div>
                      <div><span className="text-slate-400">Skill:</span> <span className="font-mono text-cyan-400">{selectedNode.skill || 'N/A'}</span></div>
                      <div><span className="text-slate-400">Entradas:</span> {selectedNode.entradas.join(', ') || '—'}</div>
                      <div><span className="text-slate-400">Salidas:</span> {selectedNode.salidas.join(', ') || '—'}</div>
                    </div>
                  ) : (
                    <p className="text-sm text-slate-400">Selecciona un nodo del grafo.</p>
                  )}
                </div>
              </div>
            ) : (
              <p className="text-sm text-slate-400">Genera primero un workflow desde Automation Builder.</p>
            )}
          </div>
        )}

        {activeTab === 'testing' && (
          <div className="space-y-6">
            <div>
              <h1 className="text-2xl font-semibold">Testing Lab</h1>
              <p className="text-sm text-slate-400">Resultados reales ejecutados por el Testing Agent mediante pytest.</p>
            </div>
            {analysis ? (
              <div className="space-y-3">
                {analysis.testing.registros.map((r, i) => (
                  <div key={i} className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="font-medium">{r.prueba}</span>
                      <span className="px-2.5 py-0.5 rounded-full text-xs bg-emerald-500/15 text-emerald-300">
                        {r.resultado} · {r.duracion_ms} ms
                      </span>
                    </div>
                    <div className="text-xs font-mono text-slate-300 bg-slate-950 p-3 rounded-xl">{r.evidencia}</div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-400">Aún no se han ejecutado pruebas.</p>
            )}
          </div>
        )}

        {activeTab === 'execution' && (
          <div className="space-y-6">
            <div>
              <h1 className="text-2xl font-semibold">Execution Center</h1>
              <p className="text-sm text-slate-400">Revisión de gobernanza, aprobación explícita y descarga de resultados reales.</p>
            </div>
            {analysis ? (
              <div className="space-y-6">
                <div className="p-6 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="font-semibold">Evaluación de Gobernanza</div>
                      <div className="text-sm text-slate-400">{analysis.governance.motivo}</div>
                    </div>
                    <span className="px-3 py-1 rounded-full text-xs bg-emerald-500/15 text-emerald-300">
                      Riesgo: {analysis.governance.nivel_riesgo}
                    </span>
                  </div>
                  <div className="flex gap-3">
                    <button
                      onClick={handleApprove}
                      disabled={approved || !analysis.governance.autorizado_para_revision}
                      className="px-5 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-sm flex items-center gap-2 disabled:opacity-50"
                    >
                      <CheckCircle2 className="w-4 h-4" />
                      <span>{approved ? 'Aprobado' : 'Aprobar Workflow'}</span>
                    </button>
                    <button
                      onClick={handleExecute}
                      disabled={!approved || loadingExec}
                      className="px-5 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm flex items-center gap-2 disabled:opacity-50"
                    >
                      <Play className="w-4 h-4" />
                      <span>{loadingExec ? 'Ejecutando...' : 'Ejecutar (/run-workflow)'}</span>
                    </button>
                  </div>
                </div>

                {execution && (
                  <div className="p-6 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-4">
                    <h3 className="font-semibold text-emerald-400">Resultados de Ejecución</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-sm">
                      <div className="p-3 rounded-xl bg-slate-950">Filas leídas: <b>{execution.consolidation.total_rows_read}</b></div>
                      <div className="p-3 rounded-xl bg-slate-950">Duplicados eliminados: <b>{execution.consolidation.duplicates_count}</b></div>
                      <div className="p-3 rounded-xl bg-slate-950">Registros consolidados: <b>{execution.consolidation.consolidated_rows}</b></div>
                      <div className="p-3 rounded-xl bg-slate-950">Errores detectados: <b className="text-amber-400">{execution.validation.errors_count}</b></div>
                    </div>

                    <div className="flex flex-wrap gap-3">
                      {execution.artifacts.map((art) => (
                        <a
                          key={art.name}
                          href={art.url}
                          download
                          className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm flex items-center gap-2 text-cyan-300"
                        >
                          <Download className="w-4 h-4" />
                          <span>{art.name}</span>
                        </a>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <p className="text-sm text-slate-400">Analiza primero un workflow en Automation Builder.</p>
            )}
          </div>
        )}

        {activeTab === 'skills' && (
          <div className="space-y-6">
            <div>
              <h1 className="text-2xl font-semibold">Skills Library</h1>
              <p className="text-sm text-slate-400">Catálogo de herramientas deterministas reutilizables en src/skills/.</p>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {skills.map((s) => (
                <div key={s.id} className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-semibold text-cyan-300">{s.id}</span>
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-500/15 text-emerald-300">
                      v{s.version} · {s.status}
                    </span>
                  </div>
                  <p className="text-sm text-slate-300">{s.description}</p>
                  <div className="text-xs text-slate-500">
                    Responsable: {s.owner} · Tests: {s.has_tests ? 'Sí' : 'No'}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeTab === 'coherence' && (
          <div className="space-y-6">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h1 className="text-2xl font-semibold">Coherence Guardian</h1>
                <p className="text-sm text-slate-400">
                  Auditoría semanal de coherencia de workflows y datos: repara lo seguro automáticamente y pregunta con alerta si hay dudas.
                </p>
              </div>
              <button
                onClick={handleRunCoherence}
                disabled={loadingCoherence}
                className="px-5 py-2.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm flex items-center gap-2 disabled:opacity-50"
              >
                <Wrench className="w-4 h-4" />
                <span>{loadingCoherence ? 'Auditando...' : 'Ejecutar Auditoría Ahora'}</span>
              </button>
            </div>

            <div className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <div className="p-2.5 rounded-xl bg-cyan-500/10 border border-cyan-500/30 text-cyan-400">
                  <CalendarClock className="w-5 h-5" />
                </div>
                <div>
                  <div className="font-semibold text-sm">Programación Semanal Activa</div>
                  <div className="text-xs text-slate-400">
                    {coherence?.schedule.description ?? 'Todos los lunes a las 09:00 (Europe/Madrid)'} · Cron:{' '}
                    <span className="font-mono text-cyan-300">{coherence?.schedule.cron ?? '0 9 * * 1'}</span>
                  </div>
                </div>
              </div>
              <span className="px-3 py-1 rounded-full text-xs bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
                Cloud Scheduler listo (infra/cloud-scheduler-coherence.yaml)
              </span>
            </div>

            <div className="space-y-3">
              <h2 className="font-semibold text-amber-300 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4" />
                <span>Alertas que requieren confirmación humana ({coherence?.pending_alerts_count ?? 0} pendientes)</span>
              </h2>
              {coherence?.alerts?.length ? (
                <div className="space-y-3">
                  {coherence.alerts.map((al) => (
                    <div key={al.id} className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="font-semibold text-slate-100">{al.title}</div>
                        <span
                          className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${
                            al.status === 'pendiente'
                              ? 'bg-amber-500/15 text-amber-300 border border-amber-500/30'
                              : 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/30'
                          }`}
                        >
                          {al.status} · severidad {al.severity}
                        </span>
                      </div>
                      <p className="text-sm text-slate-300">{al.question}</p>
                      <div className="text-xs text-slate-400">
                        Origen: <span className="font-mono text-slate-200">{al.target}</span> · Acción propuesta:{' '}
                        <span className="text-cyan-300">{al.proposed_action}</span>
                      </div>
                      {al.status === 'pendiente' ? (
                        <div className="flex flex-wrap gap-2 pt-1">
                          <button
                            onClick={() => handleResolveAlert(al.id, 'aprobar_correccion')}
                            className="px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold text-xs"
                          >
                            Confirmar y aplicar corrección
                          </button>
                          <button
                            onClick={() => handleResolveAlert(al.id, 'descartar')}
                            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs"
                          >
                            Descartar alerta
                          </button>
                        </div>
                      ) : (
                        <div className="text-xs text-emerald-400">{al.resolution_note}</div>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-slate-400">No hay alertas registradas. Ejecuta una auditoría para comprobar la coherencia.</p>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
