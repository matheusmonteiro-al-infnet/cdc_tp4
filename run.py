import group_1, group_2, group_3, group_4, group_5
from utils import menu

menu(
    title="Teste de Performance 4",
    options={
        "Grupo 1 - Heap binária": group_1.main,
        "Grupo 2 - Trie e autocomplete": group_2.main,
        "Grupo 3 - Grafos (BFS e DFS)": group_3.main,
        "Grupo 4 - Sockets TCP e UDP": group_4.main,
        "Grupo 5 - telnet e curl": group_5.main,
    }
)
