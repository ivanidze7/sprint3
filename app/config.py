import os
from typing import Optional


class Settings:
    DB_HOST: str = os.getenv("FSTR_DB_HOST", "localhost")
    DB_PORT: str = os.getenv("FSTR_DB_PORT", "5432")
    DB_LOGIN: str = os.getenv("FSTR_DB_LOGIN", "postgres")
    DB_PASS: str = os.getenv("FSTR_DB_PASS", "password")
    DB_NAME: str = os.getenv("FSTR_DB_NAME", "pereval")

    @property
    def database_url(self) -> str:
        return f"postgresql://{self.DB_LOGIN}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


settings = Settings()