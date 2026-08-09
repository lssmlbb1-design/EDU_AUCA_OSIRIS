from pathlib import Path
from pydantic import Field,SecretStr
from pydantic_settings import BaseSettings,SettingsConfigDict
class Settings(BaseSettings):
    model_config=SettingsConfigDict(env_file=".env",env_file_encoding="utf-8",extra="ignore")
    project_dir: Path=Field(default_factory=Path.cwd)
    pipeline_config: Path=Path("./config/pipeline.yaml")
    obsidian_vault: Path=Path("./vault")
    upload_dir: Path=Path("/home/dean/Note/lectures/to_process")
    education_root: Path=Path("/home/dean/Note/Education_AUCA")
    merged_dir: Path=Path("/home/dean/Note/lectures/merged")
    syllabus_dir: Path=Path("./syllabus_sources")
    syllabus_cache_file: Path=Path("./storage/syllabus_cache.json")
    anki_output_dir: Path=Path("./anki_exports")
    state_dir: Path=Path("./storage/state")
    graph_file: Path=Path("./storage/graph.json")
    index_file: Path=Path("./storage/index.json")
    quiz_history_file: Path=Path("./storage/quiz_history.json")
    grades_file: Path=Path("./storage/grades.json")
    llm_provider: str="mock"; llm_model: str="mock"; llm_api_key: SecretStr=SecretStr("")
    nbllm_provider: str="mock"; nbllm_model: str="mock"; nbllm_api_key: SecretStr=SecretStr("")
    llm_timeout: float=60; llm_retries: int=2
    max_source_bytes: int=50_000_000; max_context_chars: int=120_000
    priority_days_threshold: int=30; max_priority_multiplier: float=4.0
    duplicate_threshold: float=0.70
    telegram_bot_token: SecretStr=SecretStr(""); telegram_chat_id: str=""; telegram_college_channel: str=""
    gmail_sender: str=""; gmail_recipient: str=""
    gmail_credentials_file: Path=Path("./gmail_credentials.json"); gmail_token_file: Path=Path("./gmail_token.json")
    daily_report_hour: int=Field(default=21,ge=0,le=23); poll_interval_hours: int=Field(default=3,ge=1)
    deadline_remind_days: int=Field(default=3,ge=0); target_letter: str="A"
    mode_fake_data: bool=Field(default=True,alias="MODE_FAKE_DATA")
