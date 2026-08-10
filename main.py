from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from database.database import engine, Base
import src.models.admin
import src.models.employee
from src.routers.admin import admin_routers
from src.routers.department import department_api
from src.routers.employee import employee_api
import os

# Create database tables automatically if they do not exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Employee Management System API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(admin_routers)
app.include_router(department_api)
app.include_router(employee_api)