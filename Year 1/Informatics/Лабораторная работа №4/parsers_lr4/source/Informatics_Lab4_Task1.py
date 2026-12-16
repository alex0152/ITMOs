# Author = Serebriakov Aleksei Sergeevich
# Group = P3130
# Date = .12.2026


class Token:
    __slots__ = ("kind", "value", "line", "col")

    def __init__(self, kind: str, value, line: int, col: int):
        self.kind = kind
        self.value = value
        self.line = line
        self.col = col

    def __repr__(self):
        return f"Token({self.kind!r}, {self.value!r}, {self.line}:{self.col})"


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens: list[Token] = []

    def error(self, msg: str):
        raise SyntaxError(f"{msg} (строка {self.line}, столбец {self.col})")

    def advance(self) -> str:
        ch = self.text[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def peek(self, k: int = 0) -> str:
        p = self.pos + k
        return self.text[p] if p < len(self.text) else ""

    def tokenize(self) -> list[Token]:
        while self.pos < len(self.text):
            ch = self.text[self.pos]

            if ch in " \t\r":
                self.advance()

            elif ch == "\n":
                self.tokens.append(Token("NEWLINE", "\n", self.line, self.col))
                self.advance()

            elif ch == "#":
                while self.pos < len(self.text) and self.text[self.pos] != "\n":
                    self.advance()

            elif ch == '"':
                self.tokens.append(self._basic_string())

            elif ch == "'":
                self.tokens.append(self._literal_string())

            elif ch == "[":
                self.tokens.append(Token("LBRACKET", "[", self.line, self.col))
                self.advance()

            elif ch == "]":
                self.tokens.append(Token("RBRACKET", "]", self.line, self.col))
                self.advance()

            elif ch == "=":
                self.tokens.append(Token("EQ", "=", self.line, self.col))
                self.advance()

            elif ch == ",":
                self.tokens.append(Token("COMMA", ",", self.line, self.col))
                self.advance()

            elif ch == "{":
                self.tokens.append(Token("LBRACE", "{", self.line, self.col))
                self.advance()

            elif ch == "}":
                self.tokens.append(Token("RBRACE", "}", self.line, self.col))
                self.advance()

            elif ch == ".":
                self.tokens.append(Token("DOT", ".", self.line, self.col))
                self.advance()

            elif ch.isdigit() or (ch in "+-" and self.peek(1).isdigit()):
                self.tokens.append(self._number())

            elif ch.isalpha() or ch == "_":
                self.tokens.append(self._ident())

            else:
                self.error(f"Недопустимый символ: {ch!r}")

        self.tokens.append(Token("EOF", "", self.line, self.col))
        return self.tokens

    def _ident(self) -> Token:
        line, col = self.line, self.col
        start = self.pos
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if ch.isalnum() or ch in "_-":
                self.advance()
            else:
                break
        return Token("IDENT", self.text[start:self.pos], line, col)

    def _number(self) -> Token:
        line, col = self.line, self.col
        start = self.pos

        if self.text[self.pos] in "+-":
            self.advance()

        if (
            self.pos + 1 < len(self.text)
            and self.text[self.pos] == "0"
            and self.text[self.pos + 1] in "xob"
        ):
            self.advance()
            self.advance()
            while self.pos < len(self.text):
                ch = self.text[self.pos]
                if ch.isalnum() or ch == "_":
                    self.advance()
                else:
                    break
        else:
            while self.pos < len(self.text):
                ch = self.text[self.pos]
                if ch.isdigit() or ch == "_":
                    self.advance()
                else:
                    break

        raw = self.text[start:self.pos].replace("_", "")
        try:
            value = int(raw, 0)
        except ValueError:
            self.error(f"Некорректное целое число: {raw!r}")
        return Token("INTEGER", value, line, col)

    def _basic_string(self) -> Token:
        line, col = self.line, self.col
        self.advance()
        buf: list[str] = []

        while self.pos < len(self.text):
            ch = self.advance()
            if ch == '"':
                return Token("STRING", "".join(buf), line, col)
            if ch == "\\":
                buf.append(self._escape())
            else:
                buf.append(ch)

        self.error("Незакрытая строка")

    def _literal_string(self) -> Token:
        line, col = self.line, self.col
        self.advance()
        start = self.pos

        while self.pos < len(self.text):
            ch = self.advance()
            if ch == "'":
                return Token("STRING", self.text[start:self.pos - 1], line, col)

        self.error("Незакрытая литеральная строка")

    def _escape(self) -> str:
        ch = self.advance()
        mapping = {
            "b": "\b",
            "t": "\t",
            "n": "\n",
            "f": "\f",
            "r": "\r",
            '"': '"',
            "\\": "\\",
        }
        if ch in mapping:
            return mapping[ch]

        if ch == "u":
            raw = self.text[self.pos:self.pos + 4]
            if len(raw) != 4:
                self.error("Недостаточно символов в \\uXXXX")
            self.pos += 4
            self.col += 4
            return chr(int(raw, 16))

        if ch == "U":
            raw = self.text[self.pos:self.pos + 8]
            if len(raw) != 8:
                self.error("Недостаточно символов в \\UXXXXXXXX")
            self.pos += 8
            self.col += 8
            return chr(int(raw, 16))

        self.error(f"Неизвестная escape-последовательность: \\{ch}")


class TomlParser:
    def __init__(self, text: str):
        self.tokens = Lexer(text).tokenize()
        self.i = 0
        self.data: dict = {}
        self.current = self.data

    def peek(self, offset: int = 0) -> Token:
        p = self.i + offset
        if p >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[p]

    def consume(self) -> Token:
        t = self.tokens[self.i]
        self.i += 1
        return t

    def expect(self, kind: str) -> Token:
        t = self.peek()
        if t.kind != kind:
            self.error(f"Ожидался {kind}, получен {t.kind}")
        return self.consume()

    def error(self, msg: str):
        t = self.peek()
        raise SyntaxError(f"{msg} (строка {t.line}, столбец {t.col})")

    def parse(self) -> dict:
        while self.peek().kind != "EOF":
            if self.peek().kind == "NEWLINE":
                self.consume()
                continue

            if self.peek().kind == "LBRACKET":
                self._header()
            else:
                self._keyval()

            self._skip_to_eol()

        return self.data

    def _skip_to_eol(self):
        if self.peek().kind == "NEWLINE":
            self.consume()
        elif self.peek().kind == "EOF":
            pass
        else:
            self.error("Ожидался перевод строки")

    def _skip_newlines(self):
        while self.peek().kind == "NEWLINE":
            self.consume()

    def _key(self) -> str:
        t = self.peek()
        if t.kind not in ("IDENT", "STRING"):
            self.error("Ожидался ключ")
        self.consume()
        return str(t.value)

    def _header(self):
        self.expect("LBRACKET")
        is_array = False

        if self.peek().kind == "LBRACKET":
            is_array = True
            self.consume()

        path = [self._key()]
        while self.peek().kind == "DOT":
            self.consume()
            path.append(self._key())

        self.expect("RBRACKET")
        if is_array:
            self.expect("RBRACKET")

        self.current = self._resolve(path, is_array)

    def _keyval(self):
        path = [self._key()]
        while self.peek().kind == "DOT":
            self.consume()
            path.append(self._key())

        self.expect("EQ")
        value = self._value()
        self._assign(self.current, path, value)

    def _value(self):
        t = self.peek()

        if t.kind == "STRING":
            self.consume()
            return t.value

        if t.kind == "INTEGER":
            self.consume()
            return t.value

        if t.kind == "IDENT":
            if t.value == "true":
                self.consume()
                return True
            if t.value == "false":
                self.consume()
                return False
            self.error(f"Неизвестный идентификатор: {t.value!r}")

        if t.kind == "LBRACKET":
            return self._array()

        if t.kind == "LBRACE":
            return self._inline_table()

        self.error("Ожидалось значение")

    def _array(self) -> list:
        self.expect("LBRACKET")
        self._skip_newlines()

        if self.peek().kind == "RBRACKET":
            self.consume()
            return []

        result = []
        while True:
            result.append(self._value())
            self._skip_newlines()

            if self.peek().kind == "COMMA":
                self.consume()
                self._skip_newlines()
                if self.peek().kind == "RBRACKET":
                    self.consume()
                    break
            elif self.peek().kind == "RBRACKET":
                self.consume()
                break
            else:
                self.error("Ожидалась ',' или ']' в массиве")

        return result

    def _inline_table(self) -> dict:
        self.expect("LBRACE")
        node: dict = {}

        if self.peek().kind == "RBRACE":
            self.consume()
            return node

        while True:
            path = [self._key()]
            while self.peek().kind == "DOT":
                self.consume()
                path.append(self._key())

            self.expect("EQ")
            value = self._value()
            self._assign(node, path, value)

            if self.peek().kind == "COMMA":
                self.consume()
                continue
            if self.peek().kind == "RBRACE":
                self.consume()
                break

            self.error("Ожидалась ',' или '}' в inline-таблице")

        return node

    @staticmethod
    def _assign(node, path: list[str], value):
        if isinstance(node, list):
            node = node[-1]

        for part in path[:-1]:
            if isinstance(node, list):
                node = node[-1]
            nxt = node.get(part)
            if isinstance(nxt, (dict, list)):
                node = nxt
            else:
                node[part] = {}
                node = node[part]

        if isinstance(node, list):
            node = node[-1]
        node[path[-1]] = value

    def _resolve(self, path: list[str], is_array: bool):
        node = self.data

        for key in path[:-1]:
            if isinstance(node, list):
                node = node[-1]
            nxt = node.get(key)
            if isinstance(nxt, (dict, list)):
                node = nxt
            else:
                node[key] = {}
                node = node[key]

        if isinstance(node, list):
            node = node[-1]

        last = path[-1]

        if is_array:
            if last not in node:
                node[last] = []
            if not isinstance(node[last], list):
                self.error(f"{last!r} уже существует и не является массивом")
            item = {}
            node[last].append(item)
            return item

        if last not in node:
            node[last] = {}
        if not isinstance(node[last], dict):
            self.error(f"{last!r} уже существует и не является таблицей")
        return node[last]


def parse_toml(text: str) -> dict:
    return TomlParser(text).parse()


# Собственный бинарный формат
MAGIC = b"ITMO1"


def _put_string(s: str, out: bytearray):
    raw = s.encode("utf-8")
    out.extend(len(raw).to_bytes(4, "big"))
    out.extend(raw)


def _encode_value(value, out: bytearray):
    if isinstance(value, dict):
        out.append(ord("D"))
        out.extend(len(value).to_bytes(4, "big"))
        for k, v in value.items():
            _put_string(str(k), out)
            _encode_value(v, out)

    elif isinstance(value, list):
        out.append(ord("L"))
        out.extend(len(value).to_bytes(4, "big"))
        for item in value:
            _encode_value(item, out)

    elif isinstance(value, bool):
        out.append(ord("B"))
        out.append(1 if value else 0)

    elif isinstance(value, int):
        out.append(ord("I"))
        out.extend(value.to_bytes(8, "big", signed=True))

    elif isinstance(value, str):
        out.append(ord("S"))
        _put_string(value, out)

    elif value is None:
        out.append(ord("N"))

    else:
        raise TypeError(f"Неподдерживаемый тип: {type(value)!r}")


def binary_dumps(value) -> bytes:
    out = bytearray(MAGIC)
    _encode_value(value, out)
    return bytes(out)


# исполнение программы
def main():

    src = "../input/Task1/Saturday.toml"
    dst = "../output/Task1/Saturday.bin"

    with open(src, "r", encoding="utf-8") as f:
        text = f.read()

    obj = parse_toml(text)
    binary = binary_dumps(obj)

    with open(dst, "wb") as f:
        f.write(binary)

    print(f"Готово: {src} -> {dst}")


if __name__ == "__main__":
    main()
