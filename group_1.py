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
    ("A4", 3, 12, 3),
    ("A5", 4, 4, 2),
    ("A6", 5, 9, 3),
    ("A7", 6, 2, 2),
    ("A8", 15, 5, 2)
]

SIZES = [1000, 10000, 100000]

def ex01():
    heap = Heap("min")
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
    heap = Heap("min")
    heap.build(VALUES)
    print(f"Vetor de entrada: {VALUES}")
    print(f"Depois do build_heap: {heap.items}")
    print(heap)
    print(f"Heap válida: {heap.is_valid()}")
    print(f"Comparações: {heap.comparisons} Trocas: {heap.swaps}")

