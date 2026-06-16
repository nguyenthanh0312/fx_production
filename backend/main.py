from fastapi import FastAPI
import sys
from pathlib import Path


# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from api.routes.market import router
app = FastAPI()
app.include_router(router)