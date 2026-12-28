"""Choose one optional, unseen exercise. Only the problem leaves this process."""
import json
import re
import sys
import unicodedata
from fractions import Fraction


# Each row is an original set of operands. The order is stable across sessions.
_POOL = {
    "decimal": tuple(f"{n // 100}.{n % 100:02d}×{k}" for n, k in (
        (27, 4), (43, 7), (56, 3), (18, 8), (67, 6),
        (92, 5), (112, 4), (136, 3), (204, 7), (215, 6),
    )),
    "fraction": tuple(f"{a}/{b}+{c}/{d}" for a, b, c, d in (
        (1, 3, 1, 5), (1, 6, 1, 4), (3, 5, 1, 10), (1, 8, 3, 4), (1, 6, 2, 5),
        (3, 8, 1, 6), (3, 10, 1, 4), (2, 9, 1, 3), (2, 3, 1, 12), (1, 5, 1, 4),
    )),
    "percent": tuple(f"{x}的{y}%是多少？" for x, y in (
        (120, 15), (48, 25), (90, 40), (140, 35), (60, 45),
        (80, 55), (150, 10), (240, 20), (180, 30), (400, 8),
    )),
    "area": tuple(f"长方形长{a}厘米，宽{b}厘米，面积是多少平方厘米？" for a, b in (
        (9, 5), (7, 3), (10, 7), (11, 3), (13, 4),
        (9, 7), (8, 5), (12, 6), (14, 8), (15, 6),
    )),
}

_DECIMAL = r"[0-9]{1,3}\.[0-9]{1,4}"
_INTEGER = r"[1-9][0-9]{0,2}"


def _value(problem):
    """Use exact results as keys. This also excludes reordered or equivalent problems."""
    if not isinstance(problem, str) or not 1 <= len(problem) <= 96:
        raise ValueError
    text = unicodedata.normalize("NFKC", problem)
    if re.search(r"[0-9]\s+[0-9]", text):
        raise ValueError
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"[?。]$", "", text)
    text = re.sub(r"^(?:请)?(?:计算|求值):?", "", text)
    text = re.sub(r"(?:=多少|等于多少|=)$", "", text)

    pair = re.fullmatch(rf"({_DECIMAL})[×xX*]({_INTEGER})", text)
    reverse = re.fullmatch(rf"({_INTEGER})[×xX*]({_DECIMAL})", text)
    if pair or reverse:
        a, b = (pair or reverse).groups()
        value = Fraction(a) * Fraction(b)
        if value <= 0:
            raise ValueError
        return value

    pair = re.fullmatch(rf"({_INTEGER})/({_INTEGER})\+({_INTEGER})/({_INTEGER})", text)
    if pair:
        a, b, c, d = map(int, pair.groups())
        if a >= b or c >= d:
            raise ValueError
        return Fraction(a, b) + Fraction(c, d)

    share = re.fullmatch(rf"({_INTEGER})(?:的|[×xX*])([1-9][0-9]?)%(?:是多少)?", text)
    if share:
        total, percent = map(int, share.groups())
        return Fraction(total * percent, 100)

    rectangle = re.fullmatch(
        rf"长方形的?长(?:是|为)?({_INTEGER})厘米,宽(?:是|为)?({_INTEGER})厘米"
        r"[,。](?:它的)?面积是多少平方厘米", text)
    if rectangle:
        width, height = map(int, rectangle.groups())
        return Fraction(width * height)
    raise ValueError


def pick(topic, seen):
    """Accept only complete exercises from this conversation, without student replies."""
    if not isinstance(topic, str) or topic not in _POOL:
        return {"status": "invalid"}
    if not isinstance(seen, list) or len(seen) > 100:
        return {"status": "invalid"}
    try:
        used = {_value(problem) for problem in seen}
    except ValueError:
        return {"status": "invalid"}
    for problem in _POOL[topic]:
        if _value(problem) not in used:
            return {"status": "ready", "topic": topic, "problem": problem}
    return {"status": "exhausted"}


def _fields(pairs):
    result = dict(pairs)
    if len(pairs) != len(result):
        raise ValueError
    return result


def main():
    output = {"status": "invalid"}
    try:
        if len(sys.argv) == 1:
            raw = sys.stdin.buffer.read(32769)
            if len(raw) <= 32768:
                request = json.loads(raw.decode("utf-8"), object_pairs_hook=_fields)
                if isinstance(request, dict) and set(request) == {"topic", "seen"}:
                    output = pick(request["topic"], request["seen"])
    except (ValueError, RecursionError):
        pass  # Do not include malformed text, student data or parser messages in errors.
    sys.stdout.buffer.write((json.dumps(output, ensure_ascii=False) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
