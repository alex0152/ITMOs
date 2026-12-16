# Author = Serebriakov Aleksei Sergeevich
# Group = P3130
# Date = .12.2026


import tomli
import yaml


def convert_with_libs(src: str, dst: str):
    with open(src, "rb") as f:
        data = tomli.load(f)

    with open(dst, "w", encoding="utf-8") as f:
        yaml.safe_dump(
            data,
            f,
            allow_unicode=True,
            sort_keys=False
        )


src_path = "../input/AddTask2/Saturday.toml"
dst_path = "../output/AddTask2/Saturday.yaml"
convert_with_libs(src_path, dst_path)
print(f"Готово: {src_path} -> {dst_path}")