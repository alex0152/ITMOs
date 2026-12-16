# Author = Serebriakov Aleksei Sergeevich
# Group = P3130
# Date = .12.2026


# Чтение собственного бинарного формата
MAGIC = b"ITMO1"


def _take(data: bytes, pos: int, n: int):
    if pos + n > len(data):
        raise ValueError("Неожиданный конец бинарных данных")
    return data[pos:pos + n], pos + n


def _get_string(data: bytes, pos: int):
    raw_len, pos = _take(data, pos, 4)
    length = int.from_bytes(raw_len, "big")
    raw, pos = _take(data, pos, length)
    return raw.decode("utf-8"), pos


def _decode_value(data: bytes, pos: int):
    tag = data[pos:pos + 1]
    pos += 1

    if tag == b"D":
        raw_count, pos = _take(data, pos, 4)
        count = int.from_bytes(raw_count, "big")
        result = {}
        for _ in range(count):
            key, pos = _get_string(data, pos)
            value, pos = _decode_value(data, pos)
            result[key] = value
        return result, pos

    if tag == b"L":
        raw_count, pos = _take(data, pos, 4)
        count = int.from_bytes(raw_count, "big")
        result = []
        for _ in range(count):
            value, pos = _decode_value(data, pos)
            result.append(value)
        return result, pos

    if tag == b"S":
        return _get_string(data, pos)

    if tag == b"I":
        raw, pos = _take(data, pos, 8)
        return int.from_bytes(raw, "big", signed=True), pos

    if tag == b"B":
        raw, pos = _take(data, pos, 1)
        return raw != b"\x00", pos

    if tag == b"N":
        return None, pos

    raise ValueError(f"Неизвестный тег бинарного формата: {tag!r}")


def binary_loads(data: bytes):
    if data[:len(MAGIC)] != MAGIC:
        raise ValueError("Неверная сигнатура бинарного файла")

    value, pos = _decode_value(data, len(MAGIC))
    if pos != len(data):
        raise ValueError("Лишние байты после бинарного объекта")
    return value


# YAML-сериализатор
def _yaml_escape(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
         .replace('"', '\\"')
         .replace("\n", "\\n")
         .replace("\r", "\\r")
         .replace("\t", "\\t")
    )


def _yaml_scalar(value) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, str):
        return '"' + _yaml_escape(value) + '"'
    raise TypeError(f"Неподдерживаемый YAML-скаляр: {type(value)!r}")


def _yaml_key(key) -> str:
    return '"' + _yaml_escape(str(key)) + '"'


def _yaml_entry(prefix: str, value, child_indent: int, lines: list[str]):
    if isinstance(value, dict):
        if not value:
            lines.append(prefix + " {}")
        else:
            lines.append(prefix)
            _yaml_value(value, child_indent, lines)

    elif isinstance(value, list):
        if not value:
            lines.append(prefix + " []")
        else:
            lines.append(prefix)
            _yaml_value(value, child_indent, lines)

    else:
        lines.append(prefix + " " + _yaml_scalar(value))


def _yaml_dict(data: dict, indent: int, lines: list[str]):
    for key, value in data.items():
        prefix = " " * indent + _yaml_key(key) + ":"
        _yaml_entry(prefix, value, indent + 2, lines)


def _yaml_list(data: list, indent: int, lines: list[str]):
    for item in data:
        if isinstance(item, dict):
            if not item:
                lines.append(" " * indent + "- {}")
                continue

            for idx, (key, value) in enumerate(item.items()):
                if idx == 0:
                    prefix = " " * indent + "- " + _yaml_key(key) + ":"
                else:
                    prefix = " " * (indent + 2) + _yaml_key(key) + ":"
                _yaml_entry(prefix, value, indent + 4, lines)

        elif isinstance(item, list):
            if not item:
                lines.append(" " * indent + "- []")
            else:
                lines.append(" " * indent + "-")
                _yaml_value(item, indent + 2, lines)

        else:
            lines.append(" " * indent + "- " + _yaml_scalar(item))


def _yaml_value(value, indent: int, lines: list[str]):
    if isinstance(value, dict):
        if not value:
            lines.append(" " * indent + "{}")
        else:
            _yaml_dict(value, indent, lines)

    elif isinstance(value, list):
        if not value:
            lines.append(" " * indent + "[]")
        else:
            _yaml_list(value, indent, lines)

    else:
        lines.append(" " * indent + _yaml_scalar(value))


def to_yaml(value) -> str:
    lines: list[str] = []
    _yaml_value(value, 0, lines)
    return "\n".join(lines) + "\n"


def main():

    src = "../input/AddTask1/Saturday.bin"
    dst = "../output/AddTask1/Saturday.yaml"

    with open(src, "rb") as f:
        binary = f.read()

    obj = binary_loads(binary)
    yaml_text = to_yaml(obj)

    with open(dst, "w", encoding="utf-8") as f:
        f.write(yaml_text)

    print(f"Готово: {src} -> {dst}")


if __name__ == "__main__":
    main()
