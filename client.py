#client.py
#Assignment 8 
#Alberto Gaspar, Omar Juarez 
#April 30,2026
import socket



#QUERIES    

Query1= "What is the average moisture inside our kitchen fridges in the past hours, week and month?"
Query2= "What is the average water consumption per cycle across our smart dishwashers in the past hour, week and month?"
Query3= "Which house consumed more electricity in the past 24 hours, and by how much?"
#Display the queries
def query_menu():
    print("[CLIENT]:Please select A query:")
    print("--------------------------------")
    print(f"1. {Query1}")
    print(f"2. {Query2}")
    print(f"3. {Query3}")
    print("--------------------------------")
    print(" Q for quit")
#STAYED THE SAME
def validate_ip(ip):
   
    parts = ip.split('.')
    if len(parts) != 4:
        return False
    for part in parts:
        if not part.isdigit():
            return False
        if not (0 <= int(part) <= 255):
            return False
    return True

def start_client():
#check client ip valid
    while True:
        server_ip = input("Enter the server IP address: ").strip()
        if validate_ip(server_ip):
            break
        else:
            print("[ERROR] Invalid IP address format. Please use the format X.X.X.X ")

  #if valid then try port number
    while True:
        try:
            port = int(input("Enter the server port number: "))
            if 1024 <= port <= 65535:
                break
            else:
                print("[ERROR] Port number must be between 1024 and 65535.")
        except ValueError:
            print("[ERROR] Invalid port number. Please enter a numeric value.")
#both valid then connect 

    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((server_ip, port))
        print(f"\n[CLIENT] Successfully connected to {server_ip}:{port}\n")
    except ConnectionRefusedError:
        print(f"[ERROR] Connection refused.")
        return
    except socket.timeout:
        print(f"[ERROR] Connection timed out.")
        return
    except OSError as e:
        print(f"[ERROR] Could not connect to server: {e}")
        return

   #UPDATE THE LOOP

    while True:
        query_menu()
        choice = input("Which Query would you like to select?(1,2,3 or Q)").strip()
        if choice.lower() =='q':
            print("[CLIENT] Connection Closed!")
            break
        

        if choice =='1':
            query = Query1
            print("[CLIENT]: Sending Query1")
        elif choice =='2':
            query = Query2
            print("[CLIENT]: Sending Query2")
        elif choice =='3':
            query = Query3
            print("[CLIENT]: Sending Query3")
        else:
            print("[CLIENT]: Sorry this query cannot be processed. Please try one of the supported queries")
            continue
    
        client_socket.send(query.encode('utf-8'))
        response = client_socket.recv(4096).decode('utf-8')
        print(f"[CLIENT] Server response: {response}\n")
        

    #close 
    client_socket.close()

if __name__ == "__main__":
    start_client()
