import socket
import threading
from utils import menu, log, open_tcp_server, tcp_server, reply_echo, BUFFER

HOST = "127.0.0.1"
EX01_PORT = 5001
EX02_PORT = 5002
EX03_PORT = 5003
EX04_PORT = 5004
EX05_PORT = 5005
LIMIT = 1000

def reply_received(msg):
    return "Mensagem recebida"

def reply_upper(msg):
    return msg.upper()

def reply_iot(msg):
    parts = msg.split()
    if len(parts) != 2 or not parts[1].isdigit():
        return "ERRO: formato esperado ID_DISPOSITIVO CONSUMO"
    device, consumption = parts[0], int(parts[1])
    if consumption > LIMIT:
        return f"{device} ALERTA"
    return f"{device} NORMAL"

def tcp_client(port):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, port))
    print("Conectado. Digite as mensagens ('sair' para terminar).")
    while True:
        msg = input("> ")
        if msg == "sair":
            break
        client.sendall(msg.encode())
        print(client.recv(BUFFER).decode())
    client.close()

def udp_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((HOST, EX02_PORT))
    print(f"Servidor UDP aguardando mensagens em {HOST}:{EX02_PORT} (Ctrl + C para encerrar)")
    try:
        while True:
            data, addr = server.recvfrom(BUFFER)
            msg = data.decode().strip()
            log(addr, msg)
            server.sendto(reply_upper(msg).encode(), addr)
    except KeyboardInterrupt:
        print("\nServidor encerrado")
    server.close()

def udp_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print("Digite as mensagens ('sair' para terminar).")
    while True:
        msg = input("> ")
        if msg == "sair":
            break
        client.sendto(msg.encode(), (HOST, EX02_PORT))
        data, _ = client.recvfrom(BUFFER)
        print(data.decode())
    client.close()

def broadcast(text, clients, sender):
    for other in clients:
        if other is not sender:
            other.sendall((text + "\n").encode())

def chat_handle(conn, addr, clients):
    name = conn.recv(BUFFER).decode().strip()
    clients.append(conn)
    log(addr, f"{name} entrou no chat")
    broadcast(f"*** {name} entrou no chat", clients, conn)
    while True:
        data = conn.recv(BUFFER)
        if not data:
            break
        text = f"{name}: {data.decode().strip()}"
        log(addr, text)
        broadcast(text, clients, conn)
    clients.remove(conn)
    log(addr, f"{name} saiu do chat")
    broadcast(f"*** {name} saiu do chat", clients, conn)
    conn.close()

def chat_server():
    server = open_tcp_server(HOST, EX05_PORT, "Servidor de chat")
    clients = []
    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=chat_handle, args=(conn, addr, clients), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServidor encerrado")
    server.close()

def chat_receive(client):
    while True:
        data = client.recv(BUFFER)
        if not data:
            break
        print(data.decode(), end="")

def chat_client():
    name = input("Seu nome: ")
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, EX05_PORT))
    client.sendall(name.encode())
    threading.Thread(target=chat_receive, args=(client,), daemon=True).start()
    print("Digite as mensagens ('sair' para terminar).")
    while True:
        msg = input()
        if msg == "sair":
            break
        client.sendall(msg.encode())
    client.shutdown(socket.SHUT_RDWR)
    client.close()

def ex01_server():
    tcp_server(HOST, EX01_PORT, reply_received)

def ex01_client():
    tcp_client(EX01_PORT)

def ex03_server():
    tcp_server(HOST, EX03_PORT, reply_echo)

def ex03_client():
    tcp_client(EX03_PORT)

def ex04_server():
    tcp_server(HOST, EX04_PORT, reply_iot)

def ex04_client():
    tcp_client(EX04_PORT)

def main():
    menu(
        title="Grupo 4 - Sockets TCP e UDP",
        options={
            "Ex01 - Servidor TCP (Mensagem recebida)": ex01_server,
            "Ex01 - Cliente TCP": ex01_client,
            "Ex02 - Servidor UDP (maiúsculas)": udp_server,
            "Ex02 - Cliente UDP": udp_client,
            "Ex03 - Servidor TCP de eco": ex03_server,
            "Ex03 - Cliente TCP": ex03_client,
            "Ex04 - Servidor TCP de monitoramento IoT": ex04_server,
            "Ex04 - Cliente TCP": ex04_client,
            "Ex05 - Servidor de chat": chat_server,
            "Ex05 - Cliente de chat": chat_client,
        }
    )

if __name__ == "__main__":
    main()
