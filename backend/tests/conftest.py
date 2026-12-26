"""The module-level ASGI app must never open a researcher's database in tests."""

import os
import tempfile
from pathlib import Path

base = tempfile.TemporaryDirectory()
root = Path(base.name)
os.environ["DATABASE_URL"] = f"sqlite:///{root}/bootstrap.db"
os.environ["STORAGE_ROOT"] = str(root / "storage")
os.environ["CHROMA_PERSIST_DIRECTORY"] = "./data/chroma"
os.environ["RESEARCH_VECTORS"] = "false"
os.environ["LLM_PROVIDER"] = "none"
if not os.environ.get("RUN_NEO4J_INTEGRATION"):
    os.environ["ENABLE_GRAPHRAG"] = "false"
