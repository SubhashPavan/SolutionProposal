from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App configuration, loaded from backend/.env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Claude via Azure AI Foundry (Anthropic-native protocol)
    anthropic_foundry_key: str = ""
    anthropic_foundry_url: str = ""
    # Vision + generation model. Opus is not deployed on the Foundry endpoint yet;
    # swap this to an opus id once it is.
    vision_model: str = "claude-sonnet-4-5"
    generator_model: str = "claude-sonnet-4-5"
    router_model: str = "claude-haiku-4-5"

    # Ingestion
    pdf_dpi: int = 120
    section_window: int = 6      # pages analysed per sectioning call
    max_pages: int = 0           # 0 = all pages; set small for quick tests
    embed_model: str = "all-MiniLM-L6-v2"

    # Azure Speech (optional)
    speech_key: str = ""
    speech_region: str = ""

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:5174"]

    @property
    def llm_ready(self) -> bool:
        return bool(self.anthropic_foundry_key and self.anthropic_foundry_url)

    @property
    def speech_ready(self) -> bool:
        return bool(self.speech_key and self.speech_region)


settings = Settings()
