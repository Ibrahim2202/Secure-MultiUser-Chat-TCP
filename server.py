import socket
import threading

# Server Configuration
HOST = '127.0.0.1'
PORT = 55555

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []
nicknames = []
clients_lock = threading.Lock()

def broadcast(message):
    with clients_lock:
        for client in clients:
            try:
                client.send(message)
            except (ConnectionResetError, BrokenPipeError):
                continue

def handle_client(client):
    while True:
        try:
            message = client.recv(1024)
            if message:
                broadcast(message)
            else:
                remove_client(client)
                break
        except:
            remove_client(client)
            break

def remove_client(client):
    with clients_lock:
        if client in clients:
            index = clients.index(client)
            clients.remove(client)
            client.close()
            nickname = nicknames[index]
            nicknames.remove(nickname)
            broadcast(f"📢 {nickname} has left the chat!".encode('utf-8'))

def receive_connections():
    print(f"[RUNNING] Server is listening on port {PORT}...")
    while True:
        try:
            client, address = server.accept()
            print(f"[CONNECTED] New connection from {str(address)}")

            client.send("NICK".encode('utf-8'))
            nickname = client.recv(1024).decode('utf-8')

            with clients_lock:
                nicknames.append(nickname)
                clients.append(client)

            print(f"[NICKNAME] Username registered: {nickname}")
            broadcast(f"🎉 {nickname} joined the chat room!".encode('utf-8'))
            client.send("✅ Successfully connected to the server!".encode('utf-8'))

            thread = threading.Thread(target=handle_client, args=(client,))
            thread.daemon = True
            thread.start()
        except KeyboardInterrupt:
            print("\n[STOPPING] Server is shutting down cleanly...")
            break

if __name__ == "__main__":
    receive_connections()