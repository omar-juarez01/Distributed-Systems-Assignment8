#server.py
#MODIFY TCP SERVER
 
import socket
import psycopg2
from datetime import datetime, timedelta, timezone
import pytz
PST = pytz.timezone('America/Los_Angeles')
 
 
#using NeonDB
#ALBERTO = HOUSE A
#OMAR = HOUSE B
HOUSE_A_ = "postgresql://neondb_owner:npg_IBRMlPc1aWs9@ep-flat-unit-amrvfgyr-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
HOUSE_B_= "postgresql://neondb_owner:npg_LPVFfvs2oU3p@ep-solitary-hat-an9tubug-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
 
#Alberto Table = 327DB_virtual
#Omar Table = omar_table_virtual_virtual
House_A_table= "327DB_virtual"               #Alberto's Actual DBTable
Combined_Table= "omar_table_virtual_virtual" #omars post sharing data
House_B_table = "tableDB_virtual"            #Omar Actual DBTable pre sharing
 
######META DATA #########
#so all devices with their sensors
#(had to run few queries to determine the devices)
METADATA = {
    "House A": {
        "owner": "Alberto",
        "database": "NeonDB - House A",
        "devices": [
            {"device_id": "mdw-zkg-g12-bcq", "device_name": "SmartFridgeB",             "device_type": "refrigerator", "sensors": {"moisture": "Moisture Meter - MMFRIDGE",   "electricity": "ANMETER"},       "unit": "%RH"},
            {"device_id": "ed2baa46",         "device_name": "SmartFridgeB duplicate 1", "device_type": "refrigerator", "sensors": {"moisture": "Moisture Meter - MMFRIDGE 1 ed2baa46-2fd9-4de3-b71f-7f664cc9a947", "electricity": "ANMETER 3 ed2baa46-2fd9-4de3-b71f-7f664cc9a947"}, "unit": "%RH"},
            {"device_id": "596-67f-7t4-xti", "device_name": "Smart DishwasherB",        "device_type": "dishwasher",   "sensors": {"water": "WaterFSensor",                  "electricity": "DWammeter"},      "unit": "L/cycle"},
        ]
    },
    "House B": {
        "owner": "Omar",
        "database": "NeonDB - House B",
        "devices": [
            {"device_id": "dm2-vwx-lbt-c23", "device_name": "board1",                   "device_type": "refrigerator", "sensors": {"moisture": "Moisture Meter - MMsensor1", "electricity": "Ammeter"},       "unit": "%RH"},
            {"device_id": "f006d580",         "device_name": "board1 duplicate 1",       "device_type": "refrigerator", "sensors": {"moisture": "Moisture Meter - MMsensor1 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5", "electricity": "Ammeter 3 f006d580-3b4a-4c2b-b48b-2b402df5ebd5"}, "unit": "%RH"},
            {"device_id": "tpp-2u6-wok-464", "device_name": "dishwasherBoard",          "device_type": "dishwasher",   "sensors": {"water": "YF-S201 - Water Flow Sensor",   "electricity": "AmmeterDW"},      "unit": "L/cycle"},
        ]
    }
}
 
#ADD LINKED LIST FOR THE TIME TRAVERSALS
class linkedlist:
    def __init__(self, label, start_time):
        self.label = label
        self.start_time = start_time
        self.next = None
 
def time_stamp(now):
    hour  = linkedlist("Past Hour",  now - timedelta(hours=1))
    week  = linkedlist("Past Week",  now - timedelta(weeks=1))
    month = linkedlist("Past Month", now - timedelta(days=30))
    hour.next = week
    week.next = month
    return hour
 
#Now we can Start with the Sharing Time
#CONVERSION TO PST - April 28 2026 8:00 PM PST = April 29 2026 3:00 AM UTC
sharing_time = datetime(2026, 4, 29, 3, 0, 0, tzinfo=timezone.utc)
 
#QUERIES    
Query1= "What is the average moisture inside our kitchen fridges in the past hours, week and month?"
Query2= "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?"
Query3= "Which house consumed more electricity in the past 24 hours, and by how much?"
 
#Actual Database connection
def get_connection(db_string):
    try:
        return psycopg2.connect(db_string)
    except Exception as e:
        print(f"SERVER: Database Connection error")
        return None
#Used to determine House B Pre, or House B post
def partner_db(start_time):


    return start_time < sharing_time
 
def get_pst_timestamp():
    return datetime.now(PST).strftime('%Y-%m-%d %H:%M:%S PST')
 
#________________________________________________________________________________
#________________________________________________________________________________
#Query 1: Average Moisture
def moisture():
    now = datetime.now(timezone.utc)
    head = time_stamp(now)  # linked list of time
    DA = get_connection(HOUSE_A_)  
    DB = get_connection(HOUSE_B_)
    response = "=" * 60 + "\n"
    response += "QUERY 1: Average Moisture in Fridges\n"
    response += f"Query Time (PST): {get_pst_timestamp()}\n"
    response += "=" * 60 + "\n\n"
 
    current = head#linked list start at head
    while current:
        label = current.label
        start_time = current.start_time
        try:
            # House A - always from local table
            # Using metadata: both fridge sensors from House A
            HA_ = DA.cursor()
            HA_.execute(f"""
                SELECT AVG((payload::jsonb ->> 'Moisture Meter - MMFRIDGE')::float)
                FROM "{House_A_table}"
                WHERE time >= %s
                AND payload::jsonb->>'Moisture Meter - MMFRIDGE' IS NOT NULL
                UNION ALL
                SELECT AVG((payload::jsonb ->> 'Moisture Meter - MMFRIDGE 1 ed2baa46-2fd9-4de3-b71f-7f664cc9a947')::float)
                FROM "{House_A_table}"
                WHERE time >= %s
                AND payload::jsonb->>'Moisture Meter - MMFRIDGE 1 ed2baa46-2fd9-4de3-b71f-7f664cc9a947' IS NOT NULL
            """, (start_time, start_time,))
            rows_a = HA_.fetchall()
            vals_a = [r[0] for r in rows_a if r[0] is not None]


            if not vals_a:
                response += f"  {label}: No data available for this time window\n\n"
                current = current.next
                continue
            moisture_a = round(sum(vals_a) / len(vals_a), 4)
 
            # House B - check if pre or post sharing using partner_db()
            # Using metadata: both fridge sensors from House B
            if partner_db(start_time):
                # Pre-sharing: query Omar's DB directly
                HB_pre = DB.cursor()
                HB_pre.execute(f"""
                    SELECT AVG((payload->>'Moisture Meter - MMsensor1')::float)
                    FROM "{House_B_table}"
                    WHERE time >= %s
                    AND payload->>'Moisture Meter - MMsensor1' IS NOT NULL
                    UNION ALL
                    SELECT AVG((payload->>'Moisture Meter - MMsensor1 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5')::float)
                    FROM "{House_B_table}"
                    WHERE time >= %s
                    AND payload->>'Moisture Meter - MMsensor1 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5' IS NOT NULL
                """, (start_time, start_time,))
                rows_b = HB_pre.fetchall()
                vals_b = [r[0] for r in rows_b if r[0] is not None]
                moisture_b = round(sum(vals_b) / len(vals_b), 4) if vals_b else 0.0
                source = "House B (pre-sharing period)"
            else:
                # House B post sharing.
                HB_post = DA.cursor()
                HB_post.execute(f"""
                    SELECT AVG((payload::jsonb->>'Moisture Meter - MMsensor1')::float)
                    FROM "{Combined_Table}"
                    WHERE time >= %s
                    AND payload::jsonb->>'board_name' LIKE '%%board1%%'
                    AND payload::jsonb->>'Moisture Meter - MMsensor1' IS NOT NULL
                    UNION ALL
                    SELECT AVG((payload::jsonb->>'Moisture Meter - MMsensor1 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5')::float)
                    FROM "{Combined_Table}"
                    WHERE time >= %s
                    AND payload::jsonb->>'Moisture Meter - MMsensor1 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5' IS NOT NULL
                """, (start_time, start_time,))
                try:
                    rows_b2 = HB_post.fetchall()
                    vals_b2 = [r[0] for r in rows_b2 if r[0] is not None]
                    moisture_b = round(sum(vals_b2) / len(vals_b2), 4) if vals_b2 else 0.0
                except:
                    moisture_b = 0.0
                source = "House B (post-sharing period)"
 
            combined = round((moisture_a + moisture_b) / 2, 4)
            response += f"  {label}:\n"
            response += f"    House A (Alberto): {moisture_a} %RH\n"
            response += f"    House B (Omar):    {moisture_b} %RH\n"
            response += f"    Combined Average:  {combined} %RH\n"
            response += f"    Source: {source}\n\n"
 
        except Exception as e:
            response += f"  {label}: Error retrieving data - {e}\n\n"
 
        current = current.next  # move to next node in linked list
 
    if DA: DA.close()
    if DB: DB.close()
    return response
 #__________________________________________________________________________
# Query 2: Water Consumption


def process_water_query():
    now = datetime.now(timezone.utc)
    head = time_stamp(now)  # linked list of time windows
    response = "=" * 60 + "\n"
    response += "QUERY 2: Average Water Consumption per Dishwasher Cycle\n"
    response += f"Query Time (PST): {get_pst_timestamp()}\n"
    response += "=" * 60 + "\n\n"
    HA_conn = get_connection(HOUSE_A_)
    HB_conn = get_connection(HOUSE_B_)
 
    #SAME THING AS THE QUERY 1: DIFFERENCE IS THE DEVICES
    current = head
    while current:
        label = current.label
        start_time = current.start_time
        try:
            # House A water - always from local table
            # Using metadata: WaterFSensor for House A dishwasher
            HA_ = HA_conn.cursor()
            HA_.execute(f"""
                SELECT AVG((payload::jsonb->>'WaterFSensor')::float)
                FROM "{House_A_table}"
                WHERE time >= %s
                AND payload::jsonb->>'WaterFSensor' IS NOT NULL
            """, (start_time,))
            row = HA_.fetchone()
            water_a = row[0] if row and row[0] is not None else None
            if water_a is None:
                response += f"  {label}: No data available for this time window\n\n"
                current = current.next
                continue
            water_a = round(water_a, 4)
 
            # House B water - check if pre or post sharing
            # Using metadata: YF-S201 sensor for House B dishwasher
            if partner_db(start_time):
                # House B pre sharing
                HB_pre = HB_conn.cursor()
                HB_pre.execute(f"""
                    SELECT AVG((payload->>'YF-S201 - Water Flow Sensor')::float)
                    FROM "{House_B_table}"
                    WHERE time >= %s
                """, (start_time,))
                row_b = HB_pre.fetchone()
                water_b = row_b[0] if row_b and len(row_b) > 0 and row_b[0] is not None else 0.0
                water_b = round(water_b, 4) if water_b else 0.0
                source = "House B(pre-sharing period)"
            else:
                # House B post sharing
                HB_post = HA_conn.cursor()
                HB_post.execute(f"""
                    SELECT AVG((payload::jsonb->>'YF-S201 - Water Flow Sensor')::float)
                    FROM "{Combined_Table}"
                    WHERE time >= %s
                    AND payload::jsonb->>'YF-S201 - Water Flow Sensor' IS NOT NULL
                    AND payload::jsonb->>'board_name' LIKE '%%dishwasher%%'
                """, (start_time,))
                try:
                    row_b2 = HB_post.fetchone()
                    water_b = row_b2[0] if row_b2 and len(row_b2) > 0 and row_b2[0] is not None else 0.0
                except:
                    water_b = 0.0
                water_b = round(water_b, 4) if water_b else 0.0
                source = "House B (post-sharing period)"
 
            # Convert to gallons (1 L = 0.264172 gallons) - imperial units
            #round to the nearest 3 decimals
            water_a_gal = round(water_a * 0.264172, 3)
            water_b_gal = round(water_b * 0.264172, 3)
            combined_gal = round((water_a_gal + water_b_gal) / 2, 3)
            response += f"  {label}:\n"
            response += f"    House A (Alberto): {water_a_gal} gallons/cycle\n"
            response += f"    House B (Omar):    {water_b_gal} gallons/cycle\n"
            response += f"    Combined Average:  {combined_gal} gallons/cycle\n"
            response += f"    Source: {source}\n\n"
 
        except Exception as e:
            response += f"  {label}: Error retrieving data - {e}\n\n"
 
        current = current.next  # move to next node in linked list
 
    if HA_conn: HA_conn.close()
    if HB_conn: HB_conn.close()
    return response
 
#__________________________________________________________________________
# Query 3: Electricity Comparison ─────────────────────────────────────────
def process_electricity_query():
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(hours=24)
    HA_conn = get_connection(HOUSE_A_)
    HB_conn = get_connection(HOUSE_B_)
    response = "=" * 60 + "\n"
    response += "QUERY 3: Electricity Consumption: Past 24 Hours\n"
    response += f"Query Time (PST): {get_pst_timestamp()}\n"
    response += "=" * 60 + "\n\n"
    try:
        # House A electricity - using metadata to identify all ammeter sensors
        #Use all 3 devices
        HA_ = HA_conn.cursor()
        HA_.execute(f"""
            SELECT AVG((payload::jsonb->>'ANMETER')::float)
            FROM "{House_A_table}" WHERE time >= %s AND payload::jsonb ? 'ANMETER'
            UNION ALL
            SELECT AVG((payload::jsonb->>'ANMETER 3 ed2baa46-2fd9-4de3-b71f-7f664cc9a947')::float)
            FROM "{House_A_table}" WHERE time >= %s AND payload::jsonb ? 'ANMETER 3 ed2baa46-2fd9-4de3-b71f-7f664cc9a947'
            UNION ALL
            SELECT AVG((payload::jsonb->>'DWammeter')::float)
            FROM "{House_A_table}" WHERE time >= %s AND payload::jsonb ? 'DWammeter'
        """, (start_time, start_time, start_time,))
        rows_a = HA_.fetchall()
        vals_a = [r[0] for r in rows_a if r[0] is not None]
        elec_a = round(sum(vals_a), 4)
 
        # House B electricity - check if pre or post sharing
        # Using metadata to identify all ammeter sensors for House B
        if partner_db(start_time):
            # If pre sharing use House B
            HB_pre = HB_conn.cursor()
            HB_pre.execute(f"""
                SELECT AVG((payload->>'Ammeter')::float)
                FROM "{House_B_table}" WHERE time >= %s
                UNION ALL
                SELECT AVG((payload->>'Ammeter 3 f006d580-3b4a-4c2b-b48b-2b402df5ebd5')::float)
                FROM "{House_B_table}" WHERE time >= %s
                UNION ALL
                SELECT AVG((payload->>'AmmeterDW')::float)
                FROM "{House_B_table}" WHERE time >= %s
            """, (start_time, start_time, start_time,))
            rows_b = HB_pre.fetchall()
            vals_b = [r[0] for r in rows_b if r[0] is not None]
            elec_b = round(sum(vals_b), 4)
            source = "House B (pre-sharing period)"
        else:
            # if post use House B "shared_table" whcih contains omar post data
            #use all 3 devices.
            HB_post = HA_conn.cursor()
            HB_post.execute(f"""
                SELECT AVG((payload::jsonb->>'Ammeter')::float)
                FROM "{Combined_Table}" WHERE time >= %s AND payload::jsonb ? 'Ammeter'
                AND payload::jsonb->>'board_name' = 'board1'
                UNION ALL
                SELECT AVG((payload::jsonb->>'Ammeter 3 f006d580-3b4a-4c2b-b48b-2b402df5ebd5')::float)
                FROM "{Combined_Table}" WHERE time >= %s AND payload::jsonb ? 'Ammeter 3 f006d580-3b4a-4c2b-b48b-2b402df5ebd5'
                AND payload::jsonb->>'board_name' = 'board1 duplicate 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5'
                UNION ALL
                SELECT AVG((payload::jsonb->>'AmmeterDW')::float)
                FROM "{Combined_Table}" WHERE time >= %s AND payload::jsonb ? 'AmmeterDW'
                AND payload::jsonb->>'board_name' = 'dishwasherBoard'
            """, (start_time, start_time, start_time,))
            try:
                rows_b2 = HB_post.fetchall()
                vals_b2 = [r[0] for r in rows_b2 if r[0] is not None]
                elec_b = round(sum(vals_b2), 4) if vals_b2 else 0.0
            except:
                elec_b = 0.0
            source = "House B(post-sharing period)"
 #Now we want to compare both
        difference = round(abs(elec_a - elec_b), 4)
        more = "House A (Alberto)" if elec_a > elec_b else "House B (Omar)"
        less= "House A (Alberto)" if elec_a < elec_b else "House B (Omar)"
        response += f"  House A (Alberto): {elec_a} A\n"
        response += f"  House B (Omar):    {elec_b} A\n\n"
        response += f"  {more} consumed MORE electricity\n"
        response += f"  Difference: {difference} A\n"
        response += f"  Source: {source}\n\n"
        if difference > 5:
            response += f" {more} consumed more electricity in the past 24 hours than{less} .\n"
            response += f"      This may indicate a device malfunction or excessive usage.\n"
        else:
            response += f"  Both houses show similarelectricity consumption levels.\n"
 
    except Exception as e:
        response += f"  Error retrieving electricity data: {e}\n"
 
    if HA_conn: HA_conn.close()
    if HB_conn: HB_conn.close()
    return response
 
# Main menu for the query
def query_menu(message):
    if message == Query1:
        return moisture()
    elif message == Query2:
        return process_water_query()
    elif message == Query3:
        return process_electricity_query()
    else:
        return "Sorry, this query cannot be processed. Please try one of the supported queries."
 
############################################################################################                          
def start_server():
  #enter servers port
    while True:
        try:
            port = int(input("Enter the port number to listen on: "))
            if 1024 <= port <= 65535:
                break
            else:
                print("Please enter a port number between 1024 and 65535.")
        except ValueError:
            print("Invalid input. Please enter a numeric port number.")
    # Create a TCP socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
 
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind(('', port))
 
    server_socket.listen(1)
 
    print(f"\n[SERVER] Listening on port {port}...")
    print("[SERVER] Waiting for a client to connect...\n")
 
    while True:
        #if someone joins
        client_socket, client_address = server_socket.accept()
        print(f"[SERVER]  connection made with {client_address}")
 
        #incoming messages
        while True:
            try:
                data = client_socket.recv(4096)
                # if no data is recieved disconnect
                if not data:
                    print(f"[SERVER] Client {client_address} disconnected.\n")
                    break
 
                message = data.decode('utf-8')
                print(f"[SERVER] Received from client: {message}")
 
                response = query_menu(message)
                # Send back to the client
                client_socket.send(response.encode('utf-8'))
                print(f"[SERVER] Sent to client: {response}")
 
            except ConnectionResetError:
                #
                print(f"[SERVER] Client {client_address} disconnected unexpectedly.\n")
                break
        # Close the client socket
        client_socket.close()
 
if __name__ == "__main__":
    start_server()
