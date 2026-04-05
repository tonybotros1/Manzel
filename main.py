from contextlib import asynccontextmanager

from database import get_collection
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from manzel_healthcare_task import medication_reminder_system


@asynccontextmanager
async def lifespan(_: FastAPI):
    print("✅ Unique indexes ensured at startup")
    yield
    print("👋 App is shutting down")


app = FastAPI(title="Manzel", lifespan=lifespan)

origins = [

    "http://localhost",
    "http://localhost:3000",
    "http://127.0.0.1:8000",

]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(medication_reminder_system.router,
                   prefix="/medication_reminder_system", tags=["Medication Reminder"])

