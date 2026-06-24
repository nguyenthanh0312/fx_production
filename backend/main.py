from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
from pathlib import Path


# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from api.routes.market import router
from api.routes.crawl import crawl_router
from services.crawl_scheduler import scheduler_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start scheduler on startup, stop on shutdown."""
    scheduler_service.start()
    yield
    scheduler_service.shutdown()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(crawl_router)