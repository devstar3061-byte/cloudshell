from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "FLOWFORGE AI"
    app_version: str = "0.1.0"
    environment: str = "local"
    gcp_project_id: str = "telefonica26mad-306"
    gcp_region: str = "europe-west1"
    base_dir: Path = Path(__file__).resolve().parent.parent
    db_path: Path = Path(__file__).resolve().parent.parent / "data" / "flowforge.db"
    artifacts_dir: Path = Path(__file__).resolve().parent.parent / "artifacts"
    uploads_dir: Path = Path(__file__).resolve().parent.parent / "uploads"
    max_upload_size_bytes: int = 10 * 1024 * 1024  # 10 MB
    allowed_extensions: tuple[str, ...] = (".xlsx", ".xls", ".csv", ".md", ".txt", ".json")


settings = Settings()
