# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Course: Database Management System (ETCCMS304)
# University: K.R. Mangalam University
# Authors: Suman Mishra, Sukhvinder Kaur, Muskan Kumari
# Faculty: Deepika Garg
# Full-Stack FastAPI Backend Server
# =====================================================================

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.database import init_db
from backend.routers import (
    overview,
    zones_slots,
    users_vehicles,
    reservations,
    gates,
    visitors,
    violations,
    analytics,
    nosql,
    security,
    auth
)

app = FastAPI(
    title="Smart Parking Management & Allocation System API",
    description="Enterprise Full-Stack Backend for K.R. Mangalam University DBMS Capstone Project (MySQL 8.0 + MongoDB NoSQL)",
    version="2.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event: initialize database & seed data
@app.on_event("startup")
def on_startup():
    print("[System] Initializing Smart Parking Database & Schema...")
    init_db()
    print("[System] Smart Parking Backend API is ready.")

# Include All Routers
app.include_router(overview.router)
app.include_router(zones_slots.router)
app.include_router(users_vehicles.router)
app.include_router(reservations.router)
app.include_router(gates.router)
app.include_router(visitors.router)
app.include_router(violations.router)
app.include_router(analytics.router)
app.include_router(nosql.router)
app.include_router(security.router)
app.include_router(auth.router)

# Mount frontend directory for full-stack web application
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/", include_in_schema=False)
    def serve_frontend_index():
        return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))
