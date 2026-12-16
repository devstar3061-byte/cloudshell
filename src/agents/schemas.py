from typing import Any, Literal
from pydantic import BaseModel, Field


class DiscoveryResult(BaseModel):
    objetivo: str
    entradas: list[str] = Field(default_factory=list)
    operaciones: list[str] = Field(default_factory=list)
    reglas: dict[str, Any] = Field(default_factory=dict)
    salidas: list[str] = Field(default_factory=list)
    restricciones: list[str] = Field(default_factory=list)
    informacion_pendiente: list[str] = Field(default_factory=list)
    modo_inferencia: Literal["vertex_ai", "determinista_local"] = "determinista_local"


class WorkflowNode(BaseModel):
    id: str
    name: str
    type: Literal["input", "skill", "approval", "output"]
    skill: str | None = None
    entradas: list[str] = Field(default_factory=list)
    salidas: list[str] = Field(default_factory=list)
    dependencias: list[str] = Field(default_factory=list)
    estado: Literal["pendiente", "trabajando", "completado", "error", "bloqueado"] = "pendiente"
    requiere_aprobacion: bool = False
    position: dict[str, float] = Field(default_factory=lambda: {"x": 0.0, "y": 0.0})


class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str


class WorkflowPlan(BaseModel):
    nodes: list[WorkflowNode]
    edges: list[WorkflowEdge]
    requiere_aprobacion_humana: bool = True


class DeveloperPlan(BaseModel):
    skills_reutilizadas: list[str] = Field(default_factory=list)
    skills_generadas: list[str] = Field(default_factory=list)
    porcentaje_reutilizacion: float = 100.0
    boost_memoria_aplicada: str | None = None


class TestRecord(BaseModel):
    prueba: str
    resultado: Literal["superada", "fallida"]
    duracion_ms: float
    error: str | None = None
    evidencia: str
    fecha: str


class TestingReport(BaseModel):
    total_pruebas: int
    superadas: int
    fallidas: int
    registros: list[TestRecord] = Field(default_factory=list)


class GovernanceDecision(BaseModel):
    autorizado_para_revision: bool
    nivel_riesgo: Literal["bajo", "medio", "alto"]
    acciones_sensibles: list[str] = Field(default_factory=list)
    bloqueos: list[str] = Field(default_factory=list)
    motivo: str


class AgentEvent(BaseModel):
    agent_name: str
    status: Literal["pendiente", "trabajando", "completado", "error", "bloqueado"]
    activity: str
    result: str | None = None
    duration_ms: float = 0.0
    timestamp: str
