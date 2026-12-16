# Author = Serebriakov Aleksei Sergeevich
# Group = P3130
# Date = .12.2026


import time

from Informatics_Lab4_Task1 import binary_dumps, parse_toml
from Informatics_Lab4_Additional_Task1 import to_yaml, binary_loads
from Informatics_Lab4_Additional_Task2 import convert_with_libs


def check_manual(text: str, n: int = 100) -> float:
    start = time.perf_counter()
    for _ in range(n):
        obj = parse_toml(text)
        binary = binary_dumps(obj)
        obj2 = binary_loads(binary)
        to_yaml(obj2)
    return time.perf_counter() - start


def check_libs(src: str, dst: str, n: int = 100) -> float:
    start = time.perf_counter()
    for _ in range(n):
        convert_with_libs(src, dst)
    return time.perf_counter() - start


src_data = "../input/AddTask4/Saturday.toml"

with open(src_data, "r", encoding="utf-8") as f:
    toml_text = f.read()

print(f"Время работы программы без библиотек: {check_manual(toml_text)}")
print("Время работы программы c библиотеками: " +
      f"{check_libs('../input/AddTask4/Saturday.toml', '../output/AddTask4/Saturday.yaml')}")
