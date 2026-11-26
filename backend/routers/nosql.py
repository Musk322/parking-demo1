# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Router: Chapter 9 & Appendix B NoSQL MongoDB Event Logs
# =====================================================================

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List, Dict, Any
from backend.mongo_service import mongo_service
from backend.models import NoSQLEventCreate

router = APIRouter(prefix="/api/nosql", tags=["NoSQL MongoDB Extension"])

@router.get("/status")
def get_nosql_status():
    """Returns whether live MongoDB is connected or fallback engine is active."""
    return {
        "engine": "Live MongoDB (localhost:27017)" if mongo_service.is_connected else "Embedded NoSQL In-Memory Store",
        "database": "smart_parking_nosql",
        "collection": "entry_exit_events",
        "live_connected": mongo_service.is_connected
    }

@router.get("/events")
def list_events(
    event_type: Optional[str] = Query(None, description="Filter by 'entry' or 'exit'"),
    vehicle_reg: Optional[str] = Query(None, description="Filter by vehicle registration"),
    limit: int = 50
):
    """
    Appendix B.1 & B.2: Read events
    db.entry_exit_events.find({ event_type: 'entry' })
    """
    t = event_type if isinstance(event_type, str) else None
    v = vehicle_reg if isinstance(vehicle_reg, str) else None
    lim = limit if isinstance(limit, int) else 50
    return mongo_service.get_events(event_type=t, vehicle_reg=v, limit=lim)

@router.post("/events")
def create_event(payload: NoSQLEventCreate):
    """
    Appendix B.1: Insert event document
    db.entry_exit_events.insertOne({...})
    """
    doc = payload.model_dump()
    saved = mongo_service.insert_event(doc)
    return {"message": "NoSQL event document saved.", "event": saved}

@router.put("/events/{vehicle_reg}")
def update_event(vehicle_reg: str, verified: bool = True):
    """
    Appendix B.3: Update an event document
    db.entry_exit_events.updateOne({ vehicle_reg: '...' }, { $set: { verified: true } })
    """
    res = mongo_service.update_event(vehicle_reg, {"verified": verified})
    return {"message": f"Updated events for {vehicle_reg}", "result": res}

@router.delete("/events/{vehicle_reg}")
def delete_event(vehicle_reg: str, event_type: Optional[str] = None):
    """
    Appendix B.4: Delete a test event document
    db.entry_exit_events.deleteOne({ vehicle_reg: '...', event_type: 'exit' })
    """
    res = mongo_service.delete_event(vehicle_reg, event_type=event_type)
    return {"message": f"Deleted events for {vehicle_reg}", "result": res}

@router.get("/aggregate")
def aggregate_events_by_zone():
    """
    Section 9.3 & Appendix B.5: Aggregation Pipeline
    db.entry_exit_events.aggregate([
      { $group: { _id: '$zone', total_events: { $sum: 1 } } },
      { $sort: { total_events: -1 } }
    ])
    """
    return mongo_service.aggregate_by_zone()
