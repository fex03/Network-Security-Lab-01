"""TCP: Line based server."""

import socket
import threading

HOST: str = "0.0.0.0"
PORT: int = 9001

kv_store: dict[str, str] = {}
store_lock: threading.Lock = threading.Lock()


def handle_client(client_socket: socket.socket, client_address: tuple[str, int]) -> None:
    """Handle communication with a connected client in a separate thread."""
    print(f"Sto gestendo il client: {client_address} in un thread separato")

    buffer: str = ""

    while(True):
        data: bytes = client_socket.recv(4096)
        if not data:
            break

        buffer += data.decode('ascii')

        while '\n' in buffer:
            line, buffer = buffer.split('\n', 1)

            if not line:
                continue

            print(f"Received command: {line}")

            tokens: list[str] = line.split(' ', 2)
            command: str = tokens[0]

            response: str = ""

            if command == "PING":
                response = "PONG"
            elif command == "ECHO":
                if len(tokens) > 1:
                    txt: str = line.split(' ',1)[1]
                    response = txt

            elif command == "SET":
                if len(tokens) == 3:
                    with store_lock:
                        kv_store[tokens[1]] = tokens[2]
                        response = "OK"
                else:
                    response = "ERR"

            elif command == "GET":
                if len(tokens) >= 2:
                    with store_lock:
                        response = kv_store.get(tokens[1], "NOT_FOUND")
                else:
                    response = "ERR"

            else:
                response = "ERR"

            client_socket.sendall(f"{response}\n".encode('ascii'))

    client_socket.close()
    print(f"Connection closed for client: {client_address}.")


def main() -> None:
    """Initialize and run the multi-threaded TCP server."""
    server: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.bind((HOST, PORT))

    server.listen(5)
    print("Server is listening on port 9001...")

    while(True):
        client_socket, client_address = server.accept()

        t: threading.Thread = threading.Thread(target=handle_client, args=(client_socket, client_address))
        t.start()

        print(f"Success! New connection from: {client_address}")
        
if __name__ == "__main__":
    main()