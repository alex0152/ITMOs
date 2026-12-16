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


# XML-сериализатор
def _xml_escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;")
    )


def _xml_name(name) -> str:
    """
    Преобразует ключ в допустимое имя XML-элемента.
    Для расписания все ключи уже корректны, но функция
    повышает устойчивость сериализатора.
    """
    s = str(name)
    if not s:
        return "item"

    result = []
    for i, ch in enumerate(s):
        if ch.isalnum() or ch in "_-.":
            if i == 0 and not (ch.isalpha() or ch == "_"):
                result.append("_")
            else:
                result.append(ch)
        else:
            result.append("_")

    return "".join(result)


def _xml_scalar(value) -> str:
    if value is None:
        return ""
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, str):
        return _xml_escape(value)
    raise TypeError(f"Неподдерживаемый XML-скаляр: {type(value)!r}")


def _xml_node(name: str, value, level: int, lines: list[str]):
    indent = "  " * level
    tag = _xml_name(name)

    if isinstance(value, dict):
        if not value:
            lines.append(f"{indent}<{tag}/>")
            return

        lines.append(f"{indent}<{tag}>")
        for key, item in value.items():
            _xml_node(str(key), item, level + 1, lines)
        lines.append(f"{indent}</{tag}>")

    elif isinstance(value, list):
        if not value:
            lines.append(f"{indent}<{tag}/>")
            return

        lines.append(f"{indent}<{tag}>")
        for item in value:
            _xml_node("item", item, level + 1, lines)
        lines.append(f"{indent}</{tag}>")

    else:
        text = _xml_scalar(value)
        if text == "":
            lines.append(f"{indent}<{tag}/>")
        else:
            lines.append(f"{indent}<{tag}>{text}</{tag}>")


def to_xml(value, root: str = "schedule") -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>']
    _xml_node(root, value, 0, lines)
    return "\n".join(lines) + "\n"


def main():

    src = "../input/AddTask3/Saturday.bin"
    dst = "../output/AddTask3/Saturday.xml"

    with open(src, "rb") as f:
        binary = f.read()

    obj = binary_loads(binary)
    xml_text = to_xml(obj)

    with open(dst, "w", encoding="utf-8") as f:
        f.write(xml_text)

    print(f"Готово: {src} -> {dst}")


if __name__ == "__main__":
    main()
