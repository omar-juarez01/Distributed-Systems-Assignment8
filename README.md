# Assignment 8: Distributed End-to-End IoT System
**CECS 327 – Intro to Networking and Distributed Systems**  
**Team Members:** [Omar Juarez] | [Alberto Gaspar Vaquero]  
**Due Date:** April 30, 2026

---

# System Overview
In this assignment we built a distributing system that integrated multiple smart house environments.
Each of the houses has its own NeonDB database which contains its own DataNiz virtual devices.
Our system uses TCP Client and TCP Server in order to process the queries. Each teammate represents a house:
House A-> Alberto
House B-> Omar juarez
Data sharing was enabled on April 28,2026 at 8pm PST which is the boundary to presharing and postsharing.

---
# Database Setup
Table                        Location                     Contains
327DB_virtual                Alberto's NeonDB       House A historical data (all time) 
tableDB_virtual              Omar's NeonDB          House B   historical data (all time)
 omar_table_virtual_virtual  Alberto's NeonDB      House B post-sharing data only (Combined Table)

 
 ---
 ## How to connect to Database
 NeonDB uses PostgreSql databases; the server connects to both using Connection String.
 House A DB: ALberto's Connection String
 House B(pre) DB: Omar's Connection string
 House B(post) DB: Alberto's Connection String
```
HOUSE_A_ = "postgresql://neondb_owner:****@ep-flat-unit-amrvfgyr-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require" 
HOUSE_B_= "postgresql://neondb_owner:******@ep-solitary-hat-an9tubug-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
```
---
# DATANIZ/NEON DB
Dataniz was where we created our Devices, and sensors. We created the broker, destination and Connection.
we use Neondb connection string, that allowed dataniz data to be produced on NeonDb tables.


---
#Dependencies
Packages utilized: ```bash pip install psycopg2-binary pytz ```

## Architecture
- House B Pre: [Omar Juarez] — DataNiz Account, GCP VM, NeonDB Database
- House A: [Alberto Gaspar Vaquero] — DataNiz Account, GCP VM, NeonDB Database
- Combined Table(House B post) : Alberto's DB, containing Omar's Shared Data(post sharing)
- TCP Client(SSH) sends queries → TCP Server(GCP VM) --> conencts to DB--> results--> returns answer --> TCP Client

---
# Repository Structure
client.py      # TCP Client — sends queries, displays results
server.py       # TCP Server — processes distributed queries
README.md


---
#Supported Queries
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

### Start the Server (RDP VM House A)
```bash
python Server.py
# Enter Port(1024-65535): 9999
```
### Start the Client(SSH VM House B)
```bash
python client.py
# Enter Server IP[GCP External IP]: 34.59.204.50
# Enter Port:(port selected from Server): 9999
```

---

## How Our Distributed Query Process Works
```bash
sharing_time = April 29, 2026 at 3:00 AM UTC(8:00 PM PST APRIL28)
if start_time< sharing_time:
  -> Query House B direct(pre-sharing)
else:
  -> Query combined House B (post-sharing)
```
Past Hour : Omar's Post Sharing
Past Week: Omar's Pre sharing
Past Month : Omar's Pre sharing
Past 24 hours: Omar's Pre sharing

---
## Query Decision

The partner_db() function checks whether the time window falls before or after sharing.
If before, the Sharing Table will be missing data, since it only fetched since Sharing. 
Therefore, the server fetches from Omar's direct database containing his pre sharing data. 
It ensures, that each query is complete. 

---


## DataNiz Integration MetaData
The MetaData was crucial to distinguishing the devices from the Houses.
It contains the proper Device same and sensor for each SQL query needed

### Devices Used
House A devices:
  - SmartFridgeB     → moisture: "Moisture Meter - MMFRIDGE",  electricity: "ANMETER"
  - SmartFridgeB dup → moisture: "Moisture Meter - MMFRIDGE 1 ed2baa46...", electricity: "ANMETER 3 ed2baa46..."
  - Smart DishwasherB  → water: "WaterFSensor", electricity: "DWammeter"

House B devices:
  - board1            → moisture: "Moisture Meter - MMsensor1", electricity: "Ammeter"
  - board1 duplicate 1 → moisture: "Moisture Meter - MMsensor1 1 f006d580...", electricity: "Ammeter 3 f006d580..."
  - dishwasherBoard   → water: "YF-S201 - Water Flow Sensor", electricity: "AmmeterDW"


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
## Data Structure

We utilize a linked list data structure to manage through the timestamps traversal
Queries 1 and 2: Hour--> Week --> Month --> None
Each node contains a start time and label which the server traverses. 


---

## Calculations and Conversions
- Timestamps converted from UTC to PST (UTC-8)
- Water usage converted to gallons if stored in liters (1L = 0.264172 gallons)
- Electricity in Amperes
- Moisture reported as percentage (%RH)
- House A electricity = Average(anmeter) + avg(anmeter duplicate)+ average(DWammeter)
- House B electricity = average(ammeter)+ avg(ammeter duplicate) + average (ammetgerDW)

---
## House Electricitiy Comparison/Analysis
Query 3 computes the average ammeter throughout all 3 devices for each house then compares them.
House A seems to show higher electrical consumption compared to House B. Since the difference is greater
than >5; we claim that one house is more active than the other. 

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
- Dataniz table sharing isn't specific--> led to incorrect tables
Improvements:
- DataNiz can work on having a sharing dashboard that gives users control over
devices and sensors shared. With access to pre/post sharing 
