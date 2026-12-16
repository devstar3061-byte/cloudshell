export interface SkillInfo {
  id: string;
  version: string;
  owner: string;
  status: string;
  description: string;
  has_tests: boolean;
}

export interface AgentEvent {
  agent_name: string;
  status: 'pendiente' | 'trabajando' | 'completado' | 'error' | 'bloqueado';
  activity: string;
  result?: string;
  duration_ms: number;
  timestamp: string;
}

export interface WorkflowNodeData {
  id: string;
  name: string;
  type: 'input' | 'skill' | 'approval' | 'output';
  skill?: string | null;
  entradas: string[];
  salidas: string[];
  dependencias: string[];
  estado: string;
  requiere_aprobacion: boolean;
  position: { x: number; y: number };
}

export interface AnalyzeResponse {
  automation_id: string;
  execution_id: string;
  discovery: {
    objetivo: string;
    entradas: string[];
    operaciones: string[];
    salidas: string[];
    restricciones: string[];
    informacion_pendiente: string[];
    modo_inferencia: string;
  };
  workflow: {
    nodes: WorkflowNodeData[];
    edges: { id: string; source: string; target: string }[];
    requiere_aprobacion_humana: boolean;
  };
  developer: {
    skills_reutilizadas: string[];
    skills_generadas: string[];
    porcentaje_reutilizacion: number;
    boost_memoria_aplicada: string | null;
  };
  testing: {
    total_pruebas: number;
    superadas: number;
    fallidas: number;
    registros: {
      prueba: string;
      resultado: string;
      duracion_ms: number;
      error: string | null;
      evidencia: string;
      fecha: string;
    }[];
  };
  governance: {
    autorizado_para_revision: boolean;
    nivel_riesgo: string;
    acciones_sensibles: string[];
    bloqueos: string[];
    motivo: string;
  };
  events: AgentEvent[];
  metrics: {
    total_duration_ms: number;
    skills_reused: number;
    skills_generated: number;
    tests_passed: number;
    tests_failed: number;
  };
}

export interface ExecutionResponse {
  automation_id: string;
  status: string;
  steps_executed: {
    node_id: string;
    name: string;
    skill: string;
    status: string;
    duration_ms: number;
  }[];
  consolidation: {
    total_rows_read: number;
    consolidated_rows: number;
    duplicates_count: number;
    duplicates_removed: { clave: string; archivo_origen: string; motivo: string }[];
  };
  validation: {
    total_checked: number;
    valid_count: number;
    invalid_count: number;
    errors_count: number;
    errors: { record_id: string; archivo_origen: string; campo: string; motivo: string }[];
  };
  summary_markdown: string;
  artifacts: { name: string; url: string }[];
}

export interface CoherenceAlert {
  id: string;
  severity: 'alta' | 'media' | 'baja';
  scope: string;
  target: string;
  title: string;
  question: string;
  proposed_action: string;
  status: string;
  resolution_note?: string;
}

export interface CoherenceStatus {
  schedule: {
    cron: string;
    timezone: string;
    description: string;
    active: boolean;
  };
  pending_alerts_count: number;
  runs: {
    id: string;
    trigger_type: string;
    checked_workflows: number;
    checked_datasets: number;
    auto_fixed_count: number;
    alerts_count: number;
    auto_fixed: { scope: string; target: string; action: string }[];
    created_at: string;
  }[];
  alerts: CoherenceAlert[];
}
