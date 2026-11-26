// =====================================================================
// Capstone Assignment: Smart Parking Management & Allocation System
// Chapter 9 & Appendix B: MongoDB NoSQL Event Log Extension
// =====================================================================

// B.1 Select database and inspect documents
use smart_parking_nosql;

// Create collection
db.createCollection("entry_exit_events");

// Insert sample event documents
db.entry_exit_events.insertMany([
  {
    vehicle_reg: "DL01AB1002",
    zone: "Zone B",
    event_type: "entry",
    gate: "Gate 1",
    timestamp: new Date("2026-11-14T09:20:00Z"),
    tags: ["student", "bike"],
    verified: true,
    metadata: { passId: "P-1001" }
  },
  {
    vehicle_reg: "DL01AB1012",
    zone: "Zone A",
    event_type: "exit",
    gate: "Gate 2",
    timestamp: new Date("2026-11-14T10:05:00Z"),
    tags: ["visitor", "car"],
    verified: false,
    metadata: { passId: "P-1002", note: "manual check" }
  },
  {
    vehicle_reg: "HR26CD2040",
    zone: "Zone B",
    event_type: "entry",
    gate: "Gate 1",
    timestamp: new Date("2026-11-14T10:30:00Z"),
    tags: ["employee", "car"],
    verified: true,
    metadata: { passId: "P-1003" }
  },
  {
    vehicle_reg: "DL01AB1002",
    zone: "Zone B",
    event_type: "exit",
    gate: "Gate 1",
    timestamp: new Date("2026-11-14T12:10:00Z"),
    tags: ["student", "bike"],
    verified: true,
    metadata: { passId: "P-1001" }
  },
  {
    vehicle_reg: "HR26CD2040",
    zone: "Zone A",
    event_type: "entry",
    gate: "Gate 3",
    timestamp: new Date("2026-11-15T08:45:00Z"),
    tags: ["employee", "car"],
    verified: true,
    metadata: { passId: "P-1004" }
  },
  {
    vehicle_reg: "UP16EF3050",
    zone: "Zone E",
    event_type: "entry",
    gate: "Gate 2",
    timestamp: new Date("2026-11-15T09:15:00Z"),
    tags: ["visitor", "EV"],
    verified: true,
    metadata: { passId: "P-1005", note: "VIP Guest" }
  }
]);

// B.2 Read events (Filter by type, vehicle, or time range)
print("--- Find Entry Events ---");
db.entry_exit_events.find({ event_type: "entry" }).pretty();

print("--- Find by Vehicle Registration ---");
db.entry_exit_events.find({ vehicle_reg: "DL01AB1002" }).pretty();

// B.3 Update an event document
db.entry_exit_events.updateOne(
  { vehicle_reg: "DL01AB1002" },
  { $set: { verified: true, updated_at: new Date() } }
);

// B.4 Delete a test event
db.entry_exit_events.deleteOne(
  { vehicle_reg: "DL01AB1012", event_type: "exit" }
);

// B.5 Aggregation Pipeline (Group by Zone and Count Events)
print("--- Aggregate Event Counts by Zone ---");
db.entry_exit_events.aggregate([
  { $group: { _id: "$zone", total_events: { $sum: 1 } } },
  { $sort: { total_events: -1 } }
]);
