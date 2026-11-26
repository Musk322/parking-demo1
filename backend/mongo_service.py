# =====================================================================
# Capstone Assignment: Smart Parking Management & Allocation System
# Chapter 9 & Appendix B: MongoDB NoSQL Event Log Service
# =====================================================================

import datetime as dt
from typing import List, Dict, Any, Optional

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "smart_parking_nosql"
COLLECTION_NAME = "entry_exit_events"

class MongoEventService:
    def __init__(self):
        self.is_connected = False
        self.collection = None
        # Fallback memory store for when MongoDB is unavailable
        self.memory_events: List[Dict[str, Any]] = []
        self._init_connection()

    def _init_connection(self):
        try:
            import pymongo
            client = pymongo.MongoClient(MONGO_URI, serverSelectionTimeoutMS=1500)
            client.admin.command('ping')
            db = client[DB_NAME]
            self.collection = db[COLLECTION_NAME]
            self.is_connected = True
            print("[MongoDB] Connected successfully to localhost:27017/smart_parking_nosql")
            self._seed_sample_documents()
        except Exception as e:
            print(f"[MongoDB Notice] Live MongoDB service ping failed: {e}. Using in-memory NoSQL engine.")
            self.is_connected = False
            self._seed_memory_documents()

    def _seed_sample_documents(self):
        if self.is_connected and self.collection is not None:
            if self.collection.count_documents({}) == 0:
                docs = self._get_sample_docs()
                self.collection.insert_many(docs)
                print(f"[MongoDB] Seeded {len(docs)} sample event documents.")

    def _seed_memory_documents(self):
        if not self.memory_events:
            self.memory_events = self._get_sample_docs()

    def _get_sample_docs(self) -> List[Dict[str, Any]]:
        return [
            {
                "vehicle_reg": "DL01AB1002",
                "zone": "Zone B",
                "event_type": "entry",
                "gate": "Gate 1",
                "timestamp": "2026-11-14T09:20:00Z",
                "tags": ["student", "bike"],
                "verified": True,
                "metadata": {"passId": "P-1001"}
            },
            {
                "vehicle_reg": "DL01AB1012",
                "zone": "Zone A",
                "event_type": "exit",
                "gate": "Gate 2",
                "timestamp": "2026-11-14T10:05:00Z",
                "tags": ["visitor", "car"],
                "verified": False,
                "metadata": {"passId": "P-1002", "note": "manual check"}
            },
            {
                "vehicle_reg": "HR26CD2040",
                "zone": "Zone B",
                "event_type": "entry",
                "gate": "Gate 1",
                "timestamp": "2026-11-14T10:30:00Z",
                "tags": ["employee", "car"],
                "verified": True,
                "metadata": {"passId": "P-1003"}
            },
            {
                "vehicle_reg": "DL01AB1002",
                "zone": "Zone B",
                "event_type": "exit",
                "gate": "Gate 1",
                "timestamp": "2026-11-14T12:10:00Z",
                "tags": ["student", "bike"],
                "verified": True,
                "metadata": {"passId": "P-1001"}
            },
            {
                "vehicle_reg": "HR26CD2040",
                "zone": "Zone A",
                "event_type": "entry",
                "gate": "Gate 3",
                "timestamp": "2026-11-15T08:45:00Z",
                "tags": ["employee", "car"],
                "verified": True,
                "metadata": {"passId": "P-1004"}
            },
            {
                "vehicle_reg": "UP16EF3050",
                "zone": "Zone E",
                "event_type": "entry",
                "gate": "Gate 2",
                "timestamp": "2026-11-15T09:15:00Z",
                "tags": ["visitor", "EV"],
                "verified": True,
                "metadata": {"passId": "P-1005", "note": "VIP Guest"}
            }
        ]

    def get_events(self, event_type: Optional[str] = None, vehicle_reg: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        query = {}
        if event_type:
            query["event_type"] = event_type
        if vehicle_reg:
            query["vehicle_reg"] = vehicle_reg

        if self.is_connected and self.collection is not None:
            cursor = self.collection.find(query).limit(limit)
            result = []
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                result.append(doc)
            return result
        else:
            filtered = self.memory_events
            if event_type:
                filtered = [d for d in filtered if d.get("event_type") == event_type]
            if vehicle_reg:
                filtered = [d for d in filtered if d.get("vehicle_reg") == vehicle_reg]
            return filtered[:limit]

    def insert_event(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        if "timestamp" not in doc:
            doc["timestamp"] = dt.datetime.utcnow().isoformat() + "Z"

        if self.is_connected and self.collection is not None:
            res = self.collection.insert_one(doc)
            doc["_id"] = str(res.inserted_id)
            return doc
        else:
            doc["_id"] = f"mem_{len(self.memory_events) + 1}"
            self.memory_events.insert(0, doc)
            return doc

    def update_event(self, vehicle_reg: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        if self.is_connected and self.collection is not None:
            res = self.collection.update_one({"vehicle_reg": vehicle_reg}, {"$set": updates})
            return {"matched_count": res.matched_count, "modified_count": res.modified_count}
        else:
            matched = 0
            modified = 0
            for d in self.memory_events:
                if d.get("vehicle_reg") == vehicle_reg:
                    matched += 1
                    d.update(updates)
                    modified += 1
                    break
            return {"matched_count": matched, "modified_count": modified}

    def delete_event(self, vehicle_reg: str, event_type: Optional[str] = None) -> Dict[str, Any]:
        query = {"vehicle_reg": vehicle_reg}
        if event_type:
            query["event_type"] = event_type

        if self.is_connected and self.collection is not None:
            res = self.collection.delete_one(query)
            return {"deleted_count": res.deleted_count}
        else:
            initial_len = len(self.memory_events)
            self.memory_events = [
                d for d in self.memory_events
                if not (d.get("vehicle_reg") == vehicle_reg and (event_type is None or d.get("event_type") == event_type))
            ]
            return {"deleted_count": initial_len - len(self.memory_events)}

    def aggregate_by_zone(self) -> List[Dict[str, Any]]:
        # Matches Section 9.3 & Appendix B.5
        if self.is_connected and self.collection is not None:
            pipeline = [
                {"$group": {"_id": "$zone", "total_events": {"$sum": 1}}},
                {"$sort": {"total_events": -1}}
            ]
            cursor = self.collection.aggregate(pipeline)
            return list(cursor)
        else:
            counts = {}
            for d in self.memory_events:
                z = d.get("zone", "Unknown")
                counts[z] = counts.get(z, 0) + 1
            sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
            return [{"_id": z, "total_events": count} for z, count in sorted_items]

mongo_service = MongoEventService()
