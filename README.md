# Assignment 8: Distributed End-to-End IoT System
**CECS 327 – Intro to Networking and Distributed Systems**  
**Team Members:** [Omar Juarez] | [Alberto Gaspar Vaquero]  
**Due Date:** April 30, 2026

---

## System Overview
In this assignment we built a distributing system that integrated multiple smart house environments. 
Each of the houses has its own NeonDB database which contains its own DataNiz virtual devices. 
Our system uses TCP Client and TCP Server in order to process the queries. Window times focus on the 
start time Sharing, if before start_time, use pre sharing(House B). If after sharing time meaning data 
exist then we use Combined table containing Omar's post data new data. Combined table also contains Alberto
new data. 
---
## Dependencies
Packages utilized: ```bash pip install psycopg2-binary pytz ```

## Architecture
- House B: [Omar Juarez] — DataNiz Account, GCP VM, NeonDB Database
- House A: [Alberto Gaspar Vaquero] — DataNiz Account, GCP VM, NeonDB Database
- Combined Table : Alberto's DB, containing Omar's Shared Data(post sharing)
- TCP Client sends queries → TCP Server processes them → pulls from DB(s) → returns result

---

## Repository Structure
client.py      # TCP Client — sends queries, displays results
server.py       # TCP Server — processes distributed queries
README.md
---

## Supported Queries
The client only accepts these three queries:
1. What is the average moisture inside our kitchen fridges in the past hours, week and month?
2. What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?
3. Which house consumed more electricity in the past 24 hours, and by how much?
Any other input will be rejected with a friendly error message.
---

## How to Run

### Prerequisites
- Python 3.11+
- NeonDB running and accessible
- DataNiz sharing enabled between teammates

### Start the Server 
```bash
python Server.py
# Enter Port(1024-65535): 3000
```
### Start the Client
```bash
python client.py
# Enter Server IP(127.0.0.1 if ran local): 
# Enter Port:(port selected from Server)
```

---

## How Our Distributed Query Process Works
```bash
sharing_time = April 29, 2026 at 3:00 AM UTC(8:00 PM PST APRIL28)
if start_time< sharing_time:
  -> Query House B direct(pre-sharing)
else:
  -> Query combined (post-sharing)
```

Past Hour queries use the combined table(post sharing)
Past Week and Past Month query go directly to House B's database(pre sharing)
House A data is always conected regardless of time. 

---
## Query Decision


The partner_db() function checks whether the time window falls before or after sharing.
If before, the Sharing Table will be missing data, since it only fetched since Sharing. 
Therefore, the server fetches from Omar's direct database containing his pre sharing data. 
It ensures, that each query is complete. 
---


## DataNiz Integration MetaData

### Devices Used
House A devices:
  - SmartFridgeB     → moisture: "Moisture Meter - MMFRIDGE",  electricity: "ANMETER"
  - SmartFridgeB dup → moisture: "Moisture Meter - MMFRIDGE 1 ed2baa46...", electricity: "ANMETER 3 ed2baa46..."
  - Smart DishwasherB  → water: "WaterFSensor", electricity: "DWammeter"

House B devices:
  - board1            → moisture: "Moisture Meter - MMsensor1", electricity: "Ammeter"
  - board1 duplicate 1 → moisture: "Moisture Meter - MMsensor1 1 f006d580...", electricity: "Ammeter 3 f006d580..."
  - dishwasherBoard   → water: "YF-S201 - Water Flow Sensor", electricity: "AmmeterDW"

The MetaData was crucial to distinguishing the devices from the Houses.
It contains the proper Device same and sensor for each SQL query needed
---
### Sharing Configuration
- Sharing enabled on: April 28,2026 at 8:00 PM PST]
- House A shared devices with House B: [ SmartFridgeB, SmartFridgeN dup, Smart DishwwasherB]
- House B shared devices with House A: [ board1, board1 duplicate1, dishwasherboard]
- Data generated before sharing began is only available in the original owner's database

---

### How House Ownership is Preserved
Each record is tagged with its source house using DataNiz device metadata
(device ID, device name, device type). This ensures data is never misattributed
even after sharing.

---
## Calculations and Conversions
- Timestamps converted from UTC to PST (UTC-8)
- Water usage converted to gallons if stored in liters (1L = 0.264172 gallons)
- Electricity in Amperes
- Moisture reported as percentage (%)

##Data Structure
We utilized a linked list in teh server that manages through the window frames in order
Past Hour , Past Week, Past Month , None(empty node)
Each node contains a label and start time. The server utilizes this to traverse the times
for Queries 1 and Queries 2. 
---
## Outputs
Query 1: Utilizes both fridge devices(main+duplicate) for each House for past hour, week, and month
Query2: Utilizes dishwasher for each house for past hour, week and month
Query3: Utilizes all 3 devices for each house for past day(24 hours). 

---
## Known Issues / DataNiz Feedback
- Pre sharing /Post Sharing configuration for Past Hour
- NeonDB table access
- Queries Menu
- Time Conversion
- Device Selection per Table
