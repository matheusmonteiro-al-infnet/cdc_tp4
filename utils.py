import socket
import time
from typing import Callable
from itertools import product
from collections import deque
from tabulate import tabulate

BUFFER = 1024

def menu(title:str, options:dict):
    names = list(options)
    while True:
        print(f"\n{"="*5} {title} {"="*5}")
        for i, name in enumerate(names, start=1):
            print(f"{i} - {name}")
        print("0 - Voltar")
        choice = input("Opção: ")
        if choice == "0":
            return
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            func = options[names[int(choice) - 1]]
            func()
        else:
            print("Opção inválida")

def average(values:list):
    return sum(values) / len(values)

def benchmark(axes:dict, measure_fn:Callable[..., tuple], metrics:list, samples:int=5):
    rows = []
    for combo in product(*axes.values()):
        results = []
        for _ in range(samples):
            results.append(measure_fn(*combo))
        row = list(combo)
        for i in range(len(metrics)):
            values = [r[i] for r in results]
            row.append(average(values))
        rows.append(row)
    headers = list(axes) + metrics
    return rows, headers

def print_table(title:str, rows:list, headers:list, floatfmt:str|list=".2f"):
    print(f"\n{title}")
    print(tabulate(
        rows,
        headers=headers,
        tablefmt="github",
        floatfmt=floatfmt)
    )

class Heap:
    def __init__(self, is_min=True, key=None):
        self.__is_min = is_min
        self.__key = key
        self.__items = []
        self.__comparisons = 0
        self.__swaps = 0

    def reset_counters(self):
        self.__comparisons = 0
        self.__swaps = 0

    @property
    def is_min(self):
        return "mínima" if self.__is_min else "máxima"

    @property
    def items(self):
        return self.__items

    @property
    def comparisons(self):
        return self.__comparisons

    @property
    def swaps(self):
        return self.__swaps

    @property
    def steps(self):
        return self.__comparisons + self.__swaps

    def __len__(self):
        return len(self.__items)

    def order(self, a, b):
        if self.__key is not None:
            a = self.__key(a)
            b = self.__key(b)
        if self.__is_min:
            return a < b
        return a > b

    def compare(self, i, j):
        self.__comparisons += 1
        return self.order(self.__items[i], self.__items[j])

    def swap(self, i, j):
        self.__items[i], self.__items[j] = self.__items[j], self.__items[i]
        self.__swaps += 1

    def push(self, value):
        self.__items.append(value)
        self.sift_up(len(self.__items) - 1)

    def sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.compare(i, parent):
                self.swap(i, parent)
                i = parent
            else:
                break

    def peek(self):
        if len(self.__items) == 0:
            return None
        return self.__items[0]

    def pop(self):
        if len(self.__items) == 0:
            return None
        top = self.__items[0]
        last = self.__items.pop()
        if len(self.__items) > 0:
            self.__items[0] = last
            self.sift_down(0)
        return top

    def sift_down(self, i):
        n = len(self.__items)
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            best = i
            if left < n and self.compare(left, best):
                best = left
            if right < n and self.compare(right, best):
                best = right
            if best == i:
                break
            self.swap(i, best)
            i = best

    def build(self, values):
        self.__items = list(values)
        last_parent = (len(self.__items) - 2) // 2
        for i in range(last_parent, -1, -1):
            self.sift_down(i)

    def is_valid(self):
        for i in range(1, len(self.__items)):
            parent = (i - 1) // 2
            if self.order(self.__items[i], self.__items[parent]):
                return False
        return True

    def __str__(self):
        if len(self.items) == 0:
            return "Heap vazia"
        n = len(self.items)
        width = max(len(str(v)) for v in self.items) + 1
        col = {}
        position = 0
        stack = []
        current = 0
        while current < n or stack:
            while current < n:
                stack.append(current)
                current = 2 * current + 1
            current = stack.pop()
            col[current] = position * width
            position += 1
            current = 2 * current + 2
        lines = []
        start = 0
        size = 1
        while start < n:
            end = min(start + size, n)
            value_line = ""
            link_line = ""
            for i in range(start, end):
                value_line += " " * (col[i] - len(value_line))
                value_line += str(self.items[i])
                left = 2 * i + 1
                right = 2 * i + 2
                if left < n:
                    middle = (col[left] + col[i]) // 2
                    link_line += " " * (middle - len(link_line)) + "/"
                if right < n:
                    middle = (col[i] + col[right]) // 2
                    link_line += " " * (middle - len(link_line)) + "\\"
            lines.append(value_line)
            if link_line:
                lines.append(link_line)
            start = end
            size *= 2
        return "\n".join(lines)

class TrieNode:
    def __init__(self):
        self.children = {}
        self.end = False
        self.count = 0

class Trie:
    def __init__(self):
        self.__root = TrieNode()
        self.__steps = 0

    def reset_counters(self):
        self.__steps = 0

    @property
    def steps(self):
        return self.__steps

    def insert(self, sequence):
        node = self.__root
        node.count += 1
        for piece in sequence:
            if piece not in node.children:
                node.children[piece] = TrieNode()
            node = node.children[piece]
            node.count += 1
            self.__steps += 1
        node.end = True

    def find_node(self, prefix):
        node = self.__root
        for piece in prefix:
            if piece not in node.children:
                return None
            node = node.children[piece]
            self.__steps += 1
        return node

    def search(self, sequence):
        node = self.find_node(sequence)
        return node is not None and node.end

    def starts_with(self, prefix):
        return self.find_node(prefix) is not None

    def count_prefix(self, prefix):
        node = self.find_node(prefix)
        if node is None:
            return 0
        return node.count

    def autocomplete(self, prefix):
        node = self.find_node(prefix)
        if node is None:
            return []
        result = []
        stack = [(node, list(prefix))]
        while stack:
            node, path = stack.pop()
            if node.end:
                result.append(path)
            for piece, child in node.children.items():
                stack.append((child, path + [piece]))
        return result

    def prefixes(self, k):
        result = []
        stack = [(self.__root, [])]
        while stack:
            node, path = stack.pop()
            if len(path) == k:
                result.append((path, node.count))
                continue
            for piece, child in node.children.items():
                stack.append((child, path + [piece]))
        return result

    def __str__(self):
        lines = []
        stack = []
        for piece, child in self.__root.children.items():
            stack.append((child, piece, 0))
        while stack:
            node, piece, depth = stack.pop()
            mark = " *" if node.end else ""
            lines.append(f"{'  ' * depth}{piece} ({node.count}){mark}")
            for child_piece, child in node.children.items():
                stack.append((child, child_piece, depth + 1))
        return "\n".join(lines)

class Graph:
    def __init__(self):
        self.__adj = {}
        self.__visits = 0
        self.__edge_checks = 0

    def reset_counters(self):
        self.__visits = 0
        self.__edge_checks = 0

    @property
    def adj(self):
        return self.__adj

    @property
    def visits(self):
        return self.__visits

    @property
    def edge_checks(self):
        return self.__edge_checks

    @property
    def steps(self):
        return self.__visits + self.__edge_checks

    def add_node(self, v):
        if v not in self.__adj:
            self.__adj[v] = []

    def add_edge(self, u, v):
        self.add_node(u)
        self.add_node(v)
        self.__adj[u].append(v)
        self.__adj[v].append(u)

    def bfs(self, start):
        visited = {start}
        queue = deque([start])
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            self.__visits += 1
            for neighbor in self.__adj[node]:
                self.__edge_checks += 1
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def dfs(self, start):
        visited = set()
        stack = [start]
        order = []
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            order.append(node)
            self.__visits += 1
            for neighbor in self.__adj[node]:
                self.__edge_checks += 1
                if neighbor not in visited:
                    stack.append(neighbor)
        return order

    def components(self):
        visited = set()
        result = []
        for v in self.__adj:
            if v not in visited:
                component = self.dfs(v)
                visited.update(component)
                result.append(component)
        return result

    def has_cycle(self):
        visited = set()
        for start in self.__adj:
            if start in visited:
                continue
            stack = [(start, None)]
            while stack:
                node, parent = stack.pop()
                if node in visited:
                    continue
                visited.add(node)
                for neighbor in self.__adj[node]:
                    if neighbor not in visited:
                        stack.append((neighbor, node))
                    elif neighbor != parent:
                        return True
        return False

    def is_tree(self):
        return len(self.components()) == 1 and not self.has_cycle()

    def __str__(self):
        lines = []
        for v, neighbors in self.__adj.items():
            lines.append(f"{v}: {neighbors}")
        return "\n".join(lines)

def log(addr, msg):
    print(f"[{time.strftime("%H:%M:%S")}] {addr[0]}:{addr[1]} -> {msg}")

def reply_echo(msg):
    return f"ECO: {msg}"

def open_tcp_server(host, port, label):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen(1)
    print(f"{label} em {host}:{port} (Ctrl + C para encerrar)")
    return server

def tcp_server(host, port, reply):
    server = open_tcp_server(host, port, "Servidor TCP")
    try:
        while True:
            conn, addr = server.accept()
            print(f"Cliente conectado: {addr[0]}:{addr[1]}")
            while True:
                data = conn.recv(BUFFER)
                if not data:
                    break
                msg = data.decode().strip()
                log(addr, msg)
                conn.sendall(reply(msg).encode())
            conn.close()
            print(f"Cliente desconectado: {addr[0]}:{addr[1]}")
    except KeyboardInterrupt:
        print("\nServidor encerrado")
    server.close()
