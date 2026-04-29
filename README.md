# Assignment 8: Distributed End-to-End IoT System
**CECS 327 – Intro to Networking and Distributed Systems**  
**Team Members:** [Omar Juarez] | [Alberto Gaspar Vaquero]  
**Due Date:** April 30, 2026

---

## System Overview
Brief description of what the system does — two smart houses, DataNiz IoT devices,
TCP client/server, and Neo4j databases working together as a distributed system.

---

## Architecture
- House A: [Omar Juarez] — DataNiz Account, GCP VM, Neo4j Database
- House B: [Alberto Gaspar Vaquero] — DataNiz Account, GCP VM, Neo4j Database
- TCP Client sends queries → TCP Server processes them → pulls from DB(s) → returns result

---

## Repository Structure
/
├── client.py          # TCP Client — sends queries, displays results
├── server.py          # TCP Server — processes distributed queries
├── db_access.py       # Database connection and query logic
├── metadata.py        # DataNiz metadata handling
├── helpers.py         # Unit conversions, timestamp handling
└── README.md
---

## Supported Queries
The client only accepts these three queries:
**Change this based on code that will be written**
1. What is the average moisture inside our kitchen fridges in the past hours, week and month?
2. What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?
3. Which house consumed more electricity in the past 24 hours, and by how much?

Any other input will be rejected with a friendly error message.

---

## How to Run

### Prerequisites
- Python 3.11+
- Neo4j running and accessible
- DataNiz sharing enabled between teammates

### Start the Server (House A VM)
```bash
python server.py
# Enter IP: 0.0.0.0
# Enter Port: 12345
```

### Start the Client (House B VM)
```bash
python client.py
# Enter Server IP: <House A External IP>
# Enter Port: 12345
```

---

## DataNiz Integration

### Devices Used
| Device | Type | House | Metric | Unit |
|--------|------|-------|--------|------|
| Device 1 | Smart Fridge | A | Moisture | % |
| Device 2 | Smart Dishwasher | A | Water Usage | Gallons |
| Device 3 | Smart Meter | A | Electricity | kWh |
| Device 4 | Smart Fridge | B | Moisture | % |
| Device 5 | Smart Dishwasher | B | Water Usage | Gallons |
| Device 6 | Smart Meter | B | Electricity | kWh |

### Sharing Configuration
- Sharing enabled on: [Date and Time in PST]
- House A shared devices with House B: [Device names]
- House B shared devices with House A: [Device names]
- Data generated before sharing began is only available in the original owner's database

---

## Distributed Query Processing

### Query Completeness Check
Before answering a query, the server checks whether the requested time window
falls before or after sharing began:
- If the window is entirely after sharing started → local DB has enough data
- If the window includes pre-sharing time → server fetches missing data from
  teammate's DB directly

### How House Ownership is Preserved
Each record is tagged with its source house using DataNiz device metadata
(device ID, device name, device type). This ensures data is never misattributed
even after sharing.

---

## Calculations and Conversions
- Timestamps converted from UTC to PST (UTC-8)
- Water usage converted to gallons if stored in liters (1L = 0.264172 gallons)
- Electricity reported in kWh
- Moisture reported as percentage (%)

---

## Individual Contributions
| Task | Owner |
|------|-------|
| TCP Client | [Name] |
| TCP Server | [Name] |
| Database Logic | [Name] |
| DataNiz Setup & Sharing | Both |
| Report | Both |

---

## Known Issues / DataNiz Feedback
- [Bug or limitation you encountered]
- Suggested improvement: [Your suggestion]
