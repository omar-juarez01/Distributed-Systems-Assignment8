#server.py
#MODIFY TCP SERVER


import socket
import psycopg2
from datetime import datetime, timedelta, timezone
import pytz
PST = pytz.timezone('America/Los_Angeles')




#using NeonDB F
#ALBERTO = HOUSE A
#OMAR = HOUSE B
HOUSE_A_ = "postgresql://neondb_owner:npg_IBRMlPc1aWs9@ep-flat-unit-amrvfgyr-pooler.c-5.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
HOUSE_B_= "postgresql://neondb_owner:npg_LPVFfvs2oU3p@ep-solitary-hat-an9tubug-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
 
#Alberto Table = 327DB_virtual
#Omar Table = omar_table_virtual_virtual


House_A_table= "327DB_virtual" #Alberto's Actual DBTable
Combined_Table= "omar_table_virtual_virtual" #Combined into one table
House_B_table = "tableDB_virtual"#Omar Actual DBTable
#Now we can Start with the Sharing Time
#CONVERSION TO PST
sharing_time = datetime(2026, 4, 29, 3, 0, 0, tzinfo=timezone.utc)


#QUERIES    


Query1= "Average Moisture in fridge during the past hour, week and month?"
Query2= "Average Water consumption per cycle on both Smart dishwashers during the past hour, week and month?"
Query3= "Which house has the greatest electricity consumption in the past 24hours?"


#Actual Database connection
def get_connection(db_string):
    try:
        return psycopg2.connect(db_string)
    except Exception as e:
        print(f"SERVER: Database Connection error")
        return None


def partner_db(start_time):
    if start_time.tzinfo is None:
        start_time = PST.localize(start_time)
    return start_time < sharing_time


#________________________________________________________________________________
#________________________________________________________________________________
#Query 1:
def moisture():
    now = datetime.now(timezone.utc)
    times = {"Past Hour": now - timedelta(hours=1), "Past Week": now - timedelta(weeks=1), "Past Month": now - timedelta(days=30)}
    DA = get_connection(HOUSE_A_)
    DB = get_connection(HOUSE_B_)
    response = "=" * 60 + "\n"
    response += "QUERY 1: Average Moisture in Kitchen Fridges\n"
    response += "=" * 60 + "\n\n"
    for label, start_time in times.items():
        try:
            cur_a = DA.cursor()
            cur_a.execute(f"""SELECT AVG((payload::jsonb ->> 'Moisture Meter - MMFRIDGE')::float)
                            FROM "{House_A_table}"
                            WHERE time >=%s
                            AND payload::jsonb ? 'Moisture Meter - MMFRIDGE'""", (start_time,))
            row = cur_a.fetchone()
            moisture_a = row[0] if row and row[0] is not None else None
            if moisture_a is None:
                response += f"  {label}: No data available for this time window\n\n"
                continue
            moisture_a = round(moisture_a, 4)


            if partner_db(start_time):
                cur_b = DB.cursor()
                cur_b.execute(f"""
                    SELECT AVG((payload->>'Moisture Meter - MMsensor1')::float)
                    FROM "{House_B_table}"
                    WHERE time >= %s
                """, (start_time,))
                row_b = cur_b.fetchone()
                moisture_b = row_b[0] if row_b and len(row_b) > 0 and row_b[0] is not None else 0.0
                moisture_b = round(moisture_b, 4) if moisture_b else 0.0
                source = "retrieved from partner DB directly (pre-sharing period)"
            else:
                cur_a2 = DA.cursor()
                cur_a2.execute(f"""
                    SELECT AVG((payload::jsonb->>'Moisture Meter - MMsensor1')::float)
                    FROM "{Combined_Table}"
                    WHERE time >= %s
                    AND payload::jsonb ? 'Moisture Meter - MMsensor1'
                    AND payload::jsonb->>'board_name' LIKE '%board1%'
                """, (start_time,))
                try:
                    row_b2 = cur_a2.fetchone()
                    moisture_b = row_b2[0] if row_b2 and len(row_b2) > 0 and row_b2[0] is not None else 0.0
                except:
                    moisture_b = 0.0
                moisture_b = round(moisture_b, 4) if moisture_b else 0.0
                source = "retrieved from local DB (post-sharing period)"


            combined = round((moisture_a + moisture_b) / 2, 4)
            response += f"  {label}:\n"
            response += f"    House A (Alberto): {moisture_a} %RH\n"
            response += f"    House B (Omar):    {moisture_b} %RH\n"
            response += f"    Combined Average:  {combined} %RH\n"
            response += f"    Source: {source}\n\n"


        except Exception as e:
            response += f"  {label}: Error retrieving data - {e}\n\n"


    if DA: DA.close()
    if DB: DB.close()
    return response


# ─── Query 2: Water Consumption ───────────────────────────────────────────────
def process_water_query():
    now = datetime.now(timezone.utc)
    timestamp = {
        "Past Hour":  now - timedelta(hours=1),
        "Past Week":  now - timedelta(weeks=1),
        "Past Month": now - timedelta(days=30)
    }
    response = "=" * 60 + "\n"
    response += "QUERY 2: Average Water Consumption per Dishwasher Cycle\n"
    response += "=" * 60 + "\n\n"
    conn_a = get_connection(HOUSE_A_)
    conn_b = get_connection(HOUSE_B_)
    for label, start_time in timestamp.items():
        try:
            cur_a = conn_a.cursor()
            cur_a.execute(f"""
                SELECT AVG((payload::jsonb ->>'WaterFSensor')::float)
                FROM "{House_A_table}"
                WHERE time >= %s
                AND payload::jsonb ? 'WaterFSensor'
            """, (start_time,))
            row = cur_a.fetchone()
            water_a = row[0] if row and row[0] is not None else None
            if water_a is None:
                response += f"  {label}: No data available for this time window\n\n"
                continue
            water_a = round(water_a, 4)


            if partner_db(start_time):
                cur_b = conn_b.cursor()
                cur_b.execute(f"""
                    SELECT AVG((payload->>'YF-S201 - Water Flow Sensor')::float)
                    FROM "{House_B_table}"
                    WHERE time >= %s
                """, (start_time,))
                row_b = cur_b.fetchone()
                water_b = row_b[0] if row_b and len(row_b) > 0 and row_b[0] is not None else 0.0
                water_b = round(water_b, 4) if water_b else 0.0
                source = "retrieved from partner DB directly (pre-sharing period)"
            else:
                cur_a2 = conn_a.cursor()
                cur_a2.execute(f"""
                    SELECT AVG((payload::jsonb->>'YF-S201 - Water Flow Sensor')::float)
                    FROM "{Combined_Table}"
                    WHERE time >= %s
                    AND payload::jsonb ? 'YF-S201 - Water Flow Sensor'
                    AND payload::jsonb->>'board_name' LIKE '%dishwasher%'
                """, (start_time,))
                try:
                    row_b2 = cur_a2.fetchone()
                    water_b = row_b2[0] if row_b2 and len(row_b2) > 0 and row_b2[0] is not None else 0.0
                except:
                    water_b = 0.0
                water_b = round(water_b, 4) if water_b else 0.0
                source = "retrieved from local DB (post-sharing period)"


            water_a_gal = round(water_a * 0.264172, 4)
            water_b_gal = round(water_b * 0.264172, 4)
            combined_gal = round((water_a_gal + water_b_gal) / 2, 4)
            response += f"  {label}:\n"
            response += f"    House A (Alberto): {water_a_gal} gallons/cycle\n"
            response += f"    House B (Omar):    {water_b_gal} gallons/cycle\n"
            response += f"    Combined Average:  {combined_gal} gallons/cycle\n"
            response += f"    Source: {source}\n\n"


        except Exception as e:
            response += f"  {label}: Error retrieving data - {e}\n\n"


    if conn_a: conn_a.close()
    if conn_b: conn_b.close()
    return response


# Query 3: Electricity Comparison ─────────────────────────────────────────
def process_electricity_query():
    now = datetime.now(timezone.utc)
    start_time = now - timedelta(hours=24)
    conn_a = get_connection(HOUSE_A_)
    conn_b = get_connection(HOUSE_B_)
    response = "=" * 60 + "\n"
    response += "QUERY 3: Electricity Consumption - Past 24 Hours\n"
    response += "=" * 60 + "\n\n"
    try:
        cur_a = conn_a.cursor()
        cur_a.execute(f"""
            SELECT
                AVG((payload::jsonb->>'ANMETER')::float),
                AVG((payload::jsonb->>'DWammeter')::float)
            FROM "{House_A_table}"
            WHERE time >= %s
            AND (payload::jsonb ? 'ANMETER' OR payload::jsonb ? 'DWammeter')
        """, (start_time,))
        result_a = cur_a.fetchone()
        fridge_a = result_a[0] if result_a[0] else 0.0
        dw_a = result_a[1] if result_a[1] else 0.0
        elec_a = round(fridge_a + dw_a, 4)


        if partner_db(start_time):
            cur_b = conn_b.cursor()
            cur_b.execute(f"""
                SELECT
                    AVG((payload->>'Ammeter')::float),
                    AVG((payload->>'AmmeterDW')::float)
                FROM "{House_B_table}"
                WHERE time >= %s
            """, (start_time,))
            result_b = cur_b.fetchone()
            source = "retrieved from partner DB directly (pre-sharing period)"
        else:
            cur_a2 = conn_a.cursor()
            cur_a2.execute(f"""
                SELECT
                    AVG((payload::jsonb->>'Ammeter')::float),
                    AVG((payload::jsonb->>'AmmeterDW')::float)
                FROM "{Combined_Table}"
                WHERE time >= %s
                AND (payload::jsonb ? 'Ammeter' OR payload::jsonb ? 'AmmeterDW')
                AND payload::jsonb->>'board_name' IN ('board1', 'dishwasherBoard',
                    'board1 duplicate 1 f006d580-3b4a-4c2b-b48b-2b402df5ebd5')
            """, (start_time,))
            try:
                result_b = cur_a2.fetchone()
                if result_b is None:
                    result_b = (0.0, 0.0)
            except:
                result_b = (0.0, 0.0)
            source = "retrieved from local DB (post-sharing period)"


        fridge_b = result_b[0] if result_b[0] else 0.0
        dw_b = result_b[1] if result_b[1] else 0.0
        elec_b = round(fridge_b + dw_b, 4)
        difference = round(abs(elec_a - elec_b), 4)
        winner = "House A (Alberto)" if elec_a > elec_b else "House B (Omar)"
        response += f"  House A (Alberto): {elec_a} A\n"
        response += f"  House B (Omar):    {elec_b} A\n\n"
        response += f"  {winner} consumed MORE electricity\n"
        response += f"  Difference: {difference} A\n"
        response += f"  Source: {source}\n\n"
        if difference > 5:
            response += f"  [!] {winner} shows unusually HIGH electricity usage.\n"
            response += f"      This may indicate a device malfunction or excessive usage.\n"
        else:
            response += f"  Both houses show similar electricity consumption levels.\n"


    except Exception as e:
        response += f"  Error retrieving electricity data: {e}\n"


    if conn_a: conn_a.close()
    if conn_b: conn_b.close()
    return response


# ─── Route Query ──────────────────────────────────────────────────────────────
def process_query(message):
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
                # data limit
                data = client_socket.recv(4096)


                # if no data is recieved disconnect
                if not data:
                    print(f"[SERVER] Client {client_address} disconnected.\n")
                    break


                message = data.decode('utf-8')
                print(f"[SERVER] Received from client: {message}")


                response = process_query(message)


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

