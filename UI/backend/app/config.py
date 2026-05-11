from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = "NHA Claims Auto-Adjudication API"
    app_version: str = "1.0.0"
    environment: str = os.getenv("APP_ENV", "local")
    azure_storage_account_url: str = os.getenv("AZURE_STORAGE_ACCOUNT_URL", "")
    azure_storage_container: str = os.getenv("AZURE_STORAGE_CONTAINER", "")
    azure_form_recognizer_endpoint: str = os.getenv("AZURE_FORM_RECOGNIZER_ENDPOINT", "")
    azure_form_recognizer_key: str = os.getenv("AZURE_FORM_RECOGNIZER_KEY", "")
    azure_openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    azure_openai_deployment: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")

    @property
    def live_mode_ready(self) -> bool:
        return all(
            [
                self.azure_storage_account_url,
                self.azure_storage_container,
                self.azure_form_recognizer_endpoint,
                self.azure_form_recognizer_key,
                self.azure_openai_endpoint,
                self.azure_openai_deployment,
            ]
        )


settings = Settings()
