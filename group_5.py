import socket
from utils import menu, print_table, log, open_tcp_server, tcp_server, reply_echo, BUFFER

HOST = "127.0.0.1"
TCP_PORT = 5000
HTTP_PORT = 8000
CLOSED_PORT = 5999
TIMEOUT = 3

DIAG_CASES = [
    ("servidor funcionando", HTTP_PORT, "/"),
    ("caminho errado", HTTP_PORT, "/naoexiste"),
    ("porta fechada", CLOSED_PORT, "/"),
]

def http_response(status, text):
    body = (text + "\n").encode()
    head = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    return head.encode() + body

def content_length(head):
    for line in head.split("\r\n"):
        if line.lower().startswith("content-length:"):
            return int(line.split(":")[1])
    return 0

def handle_request(conn, addr):
    data = conn.recv(BUFFER)
    head, _, body = data.partition(b"\r\n\r\n")
    head = head.decode()
    fields = head.split("\r\n")[0].split()
    log(addr, " ".join(fields))
    if len(fields) < 2:
        return http_response("400 Bad Request", "Requisição inválida")
    method, path = fields[0], fields[1]
    if method == "GET":
        if path == "/":
            return http_response("200 OK", "Olá! Servidor HTTP do TP4 funcionando.")
        return http_response("404 Not Found", "Página não encontrada")
    if method == "POST":
        size = content_length(head)
        while len(body) < size:
            body += conn.recv(BUFFER)
        print(f"Dados recebidos: {body.decode()}")
        return http_response("200 OK", "Dados recebidos")
    return http_response("400 Bad Request", "Método não suportado")

def http_server():
    server = open_tcp_server(HOST, HTTP_PORT, "Servidor HTTP")
    try:
        while True:
            conn, addr = server.accept()
            conn.sendall(handle_request(conn, addr))
            conn.close()
    except KeyboardInterrupt:
        print("\nServidor encerrado")
    server.close()

def diagnose(host, port, path):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT)
    code = sock.connect_ex((host, port))
    if code != 0:
        sock.close()
        return "NÃO", "-", f"porta fechada ou servidor desligado (código {code})"
    sock.sendall(f"GET {path} HTTP/1.1\r\nHost: {host}\r\n\r\n".encode())
    try:
        response = sock.recv(BUFFER).decode()
    except TimeoutError:
        response = ""
    sock.close()
    fields = response.split("\r\n")[0].split()
    if len(fields) < 2 or not fields[0].startswith("HTTP"):
        return "SIM", "-", "porta aberta, mas não responde HTTP"
    status = int(fields[1])
    if status < 400:
        return "SIM", status, "responde corretamente"
    if status < 500:
        return "SIM", status, "erro do cliente (caminho não existe)"
    return "SIM", status, "erro no próprio servidor"

def ex01():
    tcp_server(HOST, TCP_PORT, reply_echo)

def ex05():
    rows = []
    for name, port, path in DIAG_CASES:
        active, status, result = diagnose(HOST, port, path)
        rows.append([name, f"{HOST}:{port}{path}", active, status, result])
    print_table(
        title="Diagnóstico do servidor",
        rows=rows,
        headers=["caso", "endereço", "ativo e porta aberta", "status HTTP", "conclusão"]
    )

def main():
    menu(
        title="Grupo 5 - telnet e curl",
        options={
            "Ex01 - Servidor TCP de eco (testar com telnet)": ex01,
            "Ex02 a Ex04 - Servidor HTTP GET e POST (testar com curl)": http_server,
            "Ex05 - Diagnóstico do servidor": ex05,
        }
    )

if __name__ == "__main__":
    main()
