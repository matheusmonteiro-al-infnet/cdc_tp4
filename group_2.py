import random
import string
from utils import Trie, menu, benchmark, print_table

WORDS = [
    "casa",
    "casaco",
    "casamento",
    "caso",
    "carro",
    "carta",
    "gato",
    "gata",
    "galo",
    "bola",
    "bolo",
    "bolsa"
]

PREFIXES = [
    "ca",
    "cas",
    "ga",
    "bol",
    "x"
]

IPS = [
    "192.168.1.10",
    "192.168.1.20",
    "192.168.1.30",
    "192.168.2.5",
    "192.168.2.6",
    "10.0.0.1",
    "10.0.0.2",
    "10.0.1.1",
    "10.0.1.2",
    "10.0.1.3",
    "10.0.1.4",
    "172.16.0.1",
    "8.8.8.8",
    "8.8.4.4"
]

SIZES = [1000, 10000, 100000]
SEARCHES = 100

def build_words_trie():
    trie = Trie()
    for w in WORDS:
        trie.insert(w)
    return trie

def build_ip_trie():
    trie = Trie()
    for ip in IPS:
        trie.insert(ip.split("."))
    return trie

def to_network(octets):
    k = len(octets)
    full = octets + ["0"] * (4 - k)
    return f"{".".join(full)}/{8 * k}"

def most_frequent(trie, k):
    best = None
    best_count = 0
    for path, count in trie.prefixes(k):
        if count > best_count:
            best = to_network(path)
            best_count = count
    return best, best_count

def ex01():
    trie = build_words_trie()
    print(f"Palavras inseridas: {WORDS}")
    print(f"Trie (* = fim de palavra):\n{trie}")
    for w in ["casa", "cas", "bolsa", "barco"]:
        print(f"busca('{w}'): {trie.search(w)}")
    for p in PREFIXES:
        print(f"prefixo('{p}'): {trie.starts_with(p)}")

def ex02():
    trie = build_words_trie()
    for p in PREFIXES:
        words = ["".join(path) for path in trie.autocomplete(p)]
        print(f"{p} -> {words}")

def ex03():
    trie = build_words_trie()
    print(f"Trie com a contagem em cada nó:\n{trie}")
    for p in ["c"] + PREFIXES:
        print(f"Palavras com o prefixo '{p}': {trie.count_prefix(p)}")

def ex04():
    trie = build_ip_trie()
    print(f"IPs: {IPS}")
    print(f"Trie de IPs (contagem em cada nó):\n{trie}")
    for k in range(1, 5):
        prefix, _ = most_frequent(trie, k)
        print(f"k={k}: prefixo mais frequente {prefix}")

def ex05():
    trie = build_ip_trie()
    k = input("Tamanho do prefixo k (1 a 4 octetos): ")
    while not (k.isdigit() and 1 <= int(k) <= 4):
        k = input("Tamanho do prefixo k deve ser de 1 a 4: ")
    k = int(k)
    rows = []
    for path, count in trie.prefixes(k):
        rows.append([to_network(path), count])
    print_table(
        title=f"Prefixos de tamanho {k}",
        rows=rows,
        headers=[
            "prefixo",
            "IPs"
        ]
    )
    prefix, count = most_frequent(trie, k)
    print(f"\nPrefixo com mais IPs: {prefix} ({count} IPs)")

def list_search(words, target):
    comparisons = 0
    for w in words:
        comparisons += 1
        if w == target:
            return comparisons
    return comparisons

def analysis():
    def random_words(n):
        words = []
        for _ in range(n):
            size = random.randint(5, 10)
            words.append("".join(random.choices(string.ascii_lowercase, k=size)))
        return words
    def run(n):
        words = random_words(n)
        targets = random.sample(words, SEARCHES)
        trie = Trie()
        for w in words:
            trie.insert(w)
        trie.reset_counters()
        total_size = 0
        list_comparisons = 0
        for w in targets:
            trie.search(w)
            total_size += len(w)
            list_comparisons += list_search(words, w)
        return(
            total_size / SEARCHES,
            trie.steps / SEARCHES,
            list_comparisons / SEARCHES,
            list_comparisons / SEARCHES / n
        )
    rows, headers = benchmark(
        axes={"N": SIZES},
        measure_fn=run,
        metrics=[
            "tamanho L",
            "Trie passos/busca",
            "lista comparações/busca",
            "lista / N"
        ]
    )
    print_table(
        title=f"Busca: Trie x lista ({SEARCHES} buscas, média de 5 amostras)",
        rows=rows,
        headers=headers,
        floatfmt=[".0f", ".2f", ".2f", ".0f", ".2f"]
    )

def main():
    menu(
        title="Grupo 2 - Trie e autocomplete",
        options={
            "Ex01 - Trie: inserir, buscar e prefixo": ex01,
            "Ex02 - Autocomplete": ex02,
            "Ex03 - Contagem de palavras por prefixo": ex03,
            "Ex04 - Prefixo de IP mais frequente": ex04,
            "Ex05 - Prefixo de tamanho k com mais IPs": ex05,
            "Análise de desempenho - Trie x lista para N = 1000, 10000 e 100000": analysis,
        }
    )

if __name__ == "__main__":
    main()
