# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Course: Database Management System (ETCCMS304)
# University: K.R. Mangalam University
# Authors: Suman Mishra, Sukhvinder Kaur, Muskan Kumari
# Full-Stack One-Click Launcher
# =====================================================================

import os
import sys
import webbrowser
import threading
import time
import uvicorn

def open_browser():
    time.sleep(1.5)
    url = "http://localhost:8000"
    print(f"\n[Browser] Opening Smart Parking Full-Stack Application at {url} ...\n")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"[Notice] Could not auto-launch browser ({e}). Please open {url} manually.")

def main():
    print("=" * 70)
    print("  K.R. MANGALAM UNIVERSITY - DBMS CAPSTONE (ETCCMS304)")
    print("  Smart Parking Management & Allocation System")
    print("  Authors: Suman Mishra, Sukhvinder Kaur, Muskan Kumari")
    print("  Faculty Supervisor: Deepika Garg")
    print("=" * 70)
    print("\n[1/3] Initializing Dual Relational & NoSQL Database...")
    from backend.database import init_db
    init_db()

    print("[2/3] Launching FastAPI Full-Stack Web Server on http://localhost:8000 ...")
    print("      - Interactive Web App : http://localhost:8000")
    print("      - Swagger API Docs    : http://localhost:8000/docs")
    print("      - Alternative GUI     : python -m streamlit run app.py")
    print("[3/3] Ready!\n")

    # Launch browser in a background thread
    threading.Thread(target=open_browser, daemon=True).start()

    # Start Uvicorn Server
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8000, reload=False)

if __name__ == "__main__":
    main()
