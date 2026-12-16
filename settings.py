import os
from pathlib import Path
from dotenv import load_dotenv

project_dir = Path(__file__).resolve().parent

load_dotenv(project_dir / ".env", override=False, encoding="utf-8")

DATABASE_URL = os.environ["LENDFLOW_DATABASE_URL"]
