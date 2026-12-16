import sqlite3
from pathlib import Path
from app.config import settings


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    target = db_path or settings.db_path
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS automations (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                workflow_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS executions (
                id TEXT PRIMARY KEY,
                automation_id TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                finished_at TEXT,
                metrics_json TEXT,
                FOREIGN KEY (automation_id) REFERENCES automations(id)
            );

            CREATE TABLE IF NOT EXISTS agent_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                execution_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                status TEXT NOT NULL,
                message TEXT,
                duration_ms INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (execution_id) REFERENCES executions(id)
            );

            CREATE TABLE IF NOT EXISTS coherence_runs (
                id TEXT PRIMARY KEY,
                trigger_type TEXT NOT NULL DEFAULT 'manual',
                schedule_cron TEXT NOT NULL DEFAULT '0 9 * * 1',
                checked_workflows INTEGER NOT NULL DEFAULT 0,
                checked_datasets INTEGER NOT NULL DEFAULT 0,
                auto_fixed_count INTEGER NOT NULL DEFAULT 0,
                alerts_count INTEGER NOT NULL DEFAULT 0,
                auto_fixed_json TEXT NOT NULL DEFAULT '[]',
                summary_markdown TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS coherence_alerts (
                id TEXT PRIMARY KEY,
                run_id TEXT NOT NULL,
                severity TEXT NOT NULL,
                scope TEXT NOT NULL,
                target TEXT NOT NULL,
                title TEXT NOT NULL,
                question TEXT NOT NULL,
                proposed_action TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pendiente',
                resolution_note TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (run_id) REFERENCES coherence_runs(id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()
