import math
import random
from utils import Heap, menu, benchmark, print_table

VALUES = [50, 4, 10, 100, 200, 40, 250, 150, 80, 1000]

TASKS = [
    ("T1", 3, 0),
    ("T2", 1, 1),
    ("T3", 2, 2),
    ("T4", 1, 3),
    ("T5", 3, 4),
    ("T6", 2, 5)
]

PLANES = [
    ("A1", 0, 10, 4),
    ("A2", 1, 6, 3),
    ("A3", 2, 3, 2),
    ("A4", 3, 10, 5),
    ("A5", 4, 4, 2),
    ("A6", 5, 8, 1),
    ("A7", 6, 2, 2),
    ("A8", 15, 5, 2),
]

SIZES = [1000, 10000, 100000]

def ex01():
    heap = Heap()
    for v in VALUES:
        heap.push(v)
    print(f"Valores inseridos: {VALUES}")
    print(f"Heap mínima:\n{heap}")
    print(f"Menor elemento (peek): {heap.peek()}")
    for _ in range(3):
        removed = heap.pop()
        print(f"\nRemoveu o menor: {removed}")
        print(heap)
    print(f"\nHeap válida: {heap.is_valid()}")

def ex02():
    heap = Heap()
    heap.build(VALUES)
    print(f"Vetor de entrada: {VALUES}")
    print(f"Depois do build_heap: {heap.items}")
    print(heap)
    print(f"Heap válida: {heap.is_valid()}")
    print(f"Comparações: {heap.comparisons} Trocas: {heap.swaps}")

def ex03():
    heap = Heap(False)
    for v in VALUES:
        heap.push(v)
    print(f"Valores inseridos: {VALUES}")
    print(f"Heap máxima:\n{heap}")
    print(f"Maior elemento (peek): {heap.peek()}")
    for _ in range(3):
        removed = heap.pop()
        print(f"\nRemoveu o maior: {removed}")
        print(heap)
    print(f"\nHeap válida: {heap.is_valid()}")

def ex04():
    heap = Heap(key=lambda t: (t[1], t[2]))
    heap.build(TASKS)
    rows = []
    position = 1
    while len(heap) > 0:
        t_id, t_priority, t_arrival = heap.pop()
        rows.append([position, t_id, t_priority, t_arrival])
        position += 1
    print_table(
        title="Ordem de atendimento (menor prioridade primeiro, desempate pela chegada)",
        rows=rows,
        headers=["ordem", "id", "prioridade", "chegada"]
    )

def ex05():
    heap = Heap(key=lambda p: (p[1] + p[2], p[3], p[1]))
    now = 0
    next_plane = 0
    rows = []
    landed = []
    no_fuel = []
    while next_plane < len(PLANES) or len(heap) > 0:
        while next_plane < len(PLANES) and PLANES[next_plane][1] <= now:
            heap.push(PLANES[next_plane])
            next_plane += 1
        if len(heap) == 0:
            now = PLANES[next_plane][1]
            continue
        p_id, p_req, p_fuel, p_landing = heap.pop()
        limit = p_req + p_fuel
        if now > limit:
            no_fuel.append(p_id)
            rows.append([
                now,
                p_id,
                p_req,
                limit,
                p_landing,
                "sem combustível"
            ])
        else:
            landed.append(p_id)
            rows.append([
                now,
                p_id,
                p_req,
                limit,
                p_landing,
                f"pousa (pista livre em t={now + p_landing})"
            ])
            now += p_landing
    print_table(
        title="Pista do aeroporto (prioridade = limite, desempate = pouso mais curto e tempo de solicitação)",
        rows=rows,
        headers=[
            "t",
            "avião",
            "pedido",
            "limite",
            "pouso",
            "situação"
        ]
    )
    print(f"\nOrdem de pouso: {landed}")
    print(f"Sem combustível: {len(no_fuel)} {no_fuel}")

def analysis():
    def make_values(order, n):
        if order == "asc":
            return list(range(1, n + 1))
        if order == "random":
            return random.sample(range(n * 10), n)
        return list(range(n, 0, -1))
    def push_steps(is_min, values):
        heap = Heap(is_min)
        for v in values:
            heap.push(v)
        return heap.steps
    def pop_steps(is_min, values):
        heap = Heap(is_min)
        heap.build(values)
        heap.reset_counters()
        while len(heap) > 0:
            heap.pop()
        return heap.steps
    def build_steps(is_min, values):
        heap = Heap(is_min)
        heap.build(values)
        return heap.steps
    def measure_push(order, n):
        values = make_values(order, n)
        n_log_n = n * math.log2(n)
        p_min = push_steps(True, values)
        p_max = push_steps(False, values)
        return (
            p_min,
            p_min / n,
            p_min / n_log_n,
            p_max,
            p_max / n,
            p_max / n_log_n
        )
    def measure_pop(order, n):
        values = make_values(order, n)
        n_log_n = n * math.log2(n)
        p_min = pop_steps(True, values)
        p_max = pop_steps(False, values)
        return (
            p_min,
            p_min / n_log_n,
            p_max,
            p_max / n_log_n
        )
    def measure_build(order, n):
        values = make_values(order, n)
        p_min = build_steps(True, values)
        p_max = build_steps(False, values)
        return (
            p_min,
            p_min / n,
            p_max,
            p_max / n
        )

    axes = {
        "entrada": [
            "asc",
            "desc",
            "random"
        ],
        "N": SIZES
    }

    rows, headers = benchmark(
        axes=axes,
        measure_fn=measure_push,
        metrics=[
            "min passos",
            "min / N",
            "min / N*log2(N)",
            "max passos",
            "max / N",
            "max / N*log2(N)"
        ]
    )
    print_table(
        title="Push (N inserções): passos = comparações + trocas (média de 5 amostras)",
        rows=rows,
        headers=headers,
        floatfmt=["", ".0f", ".0f", ".2f", ".2f", ".0f", ".2f", ".2f"]
    )

    rows, headers = benchmark(
        axes=axes,
        measure_fn=measure_pop,
        metrics=[
            "min passos",
            "min / N*log2(N)",
            "max passos",
            "max / N*log2(N)"
        ]
    )
    print_table(
        title="Pop (N remoções): passos = comparações + trocas (média de 5 amostras)",
        rows=rows,
        headers=headers,
        floatfmt=["", ".0f", ".0f", ".2f", ".0f", ".2f"]
    )

    rows, headers = benchmark(
        axes=axes,
        measure_fn=measure_build,
        metrics=[
            "min passos",
            "min / N",
            "max passos",
            "max / N"
        ]
    )
    print_table(
        title="Build (heap montada de uma vez): passos = comparações + trocas (média de 5 amostras)",
        rows=rows,
        headers=headers,
        floatfmt=["", ".0f", ".0f", ".2f", ".0f", ".2f"]
    )

def main():
    menu(
        title="Grupo 1 - Heap Binária",
        options={
            "Ex01 - Heap mínima (inserir, remover e consultar o menor)": ex01,
            "Ex02 - build_heap": ex02,
            "Ex03 - Heap máxima": ex03,
            "Ex04 - Fila de prioridade": ex04,
            "Ex05 - Pista do aeroporto": ex05,
            "Análise de desempenho - complexidade assintótica (N = 1000, 10000 e 100000)": analysis
        }
    )

if __name__ == "__main__":
    main()
