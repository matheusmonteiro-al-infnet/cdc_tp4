import random
from utils import Graph, menu, benchmark, print_table

NODES = [
    "A",
    "B",
    "C",
    "D",
    "E",
    "F",
    "G",
    "H",
    "I",
    "J"
]

EDGES = [
    ("A", "B"),
    ("A", "C"),
    ("B", "D"),
    ("B", "E"),
    ("C", "F"),
    ("E", "G"),
    ("F", "G"),
    ("H", "I"),
]

START = "A"

TEST_GRAPHS = {
    "principal": (NODES, EDGES),
    "árvore": (
        ["A", "B", "C", "D", "E", "F"],
        [("A", "B"), ("A", "C"), ("B", "D"), ("B", "E"), ("C", "F")],
    ),
    "triângulo": (
        ["A", "B", "C"],
        [("A", "B"), ("B", "C"), ("C", "A")],
    ),
    "floresta": (
        ["A", "B", "C", "D", "E"],
        [("A", "B"), ("B", "C"), ("D", "E")],
    ),
}

SIZES = [1000, 10000, 100000]

EDGES_PER_NODE = 3

def build_graph(nodes, edges):
    graph = Graph()
    for v in nodes:
        graph.add_node(v)
    for u, v in edges:
        graph.add_edge(u, v)
    return graph

def ex01():
    graph = build_graph(NODES, EDGES)
    print(f"Lista de adjacência:\n{graph}")
    print(f"BFS a partir de {START}: {graph.bfs(START)}")

def ex02():
    graph = build_graph(NODES, EDGES)
    print(f"Lista de adjacência:\n{graph}")
    print(f"DFS a partir de {START}: {graph.dfs(START)}")

def ex03():
    graph = build_graph(NODES, EDGES)
    components = graph.components()
    for i, component in enumerate(components, start=1):
        print(f"Componente {i}: {component}")
    print(f"Quantidade de componentes conexos: {len(components)}")

def ex04():
    for name, (nodes, edges) in TEST_GRAPHS.items():
        graph = build_graph(nodes, edges)
        answer = "SIM" if graph.has_cycle() else "NÃO"
        print(f"{name}: arestas {edges} -> ciclo: {answer}")

def ex05():
    rows = []
    for name, (nodes, edges) in TEST_GRAPHS.items():
        graph = build_graph(nodes, edges)
        connected = len(graph.components()) == 1
        cycle = graph.has_cycle()
        rows.append([
            name,
            len(nodes),
            len(edges),
            "SIM" if connected else "NÃO",
            "SIM" if cycle else "NÃO",
            "SIM" if graph.is_tree() else "NÃO"
        ])
    print_table(
        title="Conexo e acíclico ao mesmo tempo (= árvore)",
        rows=rows,
        headers=[
            "grafo",
            "V",
            "E",
            "conexo",
            "ciclo",
            "conexo e acíclico"
        ]
    )

def analysis():
    def random_graph(v):
        graph = Graph()
        for node in range(v):
            graph.add_node(node)
        for node in range(1, v):
            graph.add_edge(node - 1, node)
        for _ in range(v * EDGES_PER_NODE - (v - 1)):
            a = random.randrange(v)
            b = random.randrange(v)
            graph.add_edge(a, b)
        return graph

    def run(v):
        graph = random_graph(v)
        e = v * EDGES_PER_NODE
        graph.bfs(0)
        bfs_steps = graph.steps
        graph.reset_counters()
        graph.dfs(0)
        dfs_steps = graph.steps
        return bfs_steps, bfs_steps / (v + e), dfs_steps, dfs_steps / (v + e)

    rows, headers = benchmark(
        axes={"V": SIZES},
        measure_fn=run,
        metrics=["BFS passos", "/ (V+E)", "DFS passos", "/ (V+E)"]
    )
    print_table(
        title=f"BFS x DFS com E = {EDGES_PER_NODE}V: passos = vértices visitados + arestas olhadas (média de 5 amostras)",
        rows=rows,
        headers=headers,
        floatfmt=[".0f", ".0f", ".2f", ".0f", ".2f"]
    )

def main():
    menu(
        title="Grupo 3 - Grafos (BFS e DFS)",
        options={
            "Ex01 - BFS": ex01,
            "Ex02 - DFS": ex02,
            "Ex03 - Componentes conexos": ex03,
            "Ex04 - Detectar ciclo (DFS)": ex04,
            "Ex05 - Conexo e acíclico": ex05,
            "Análise de desempenho - BFS x DFS para V = 1000, 10000 e 100000": analysis,
        }
    )

if __name__ == "__main__":
    main()
