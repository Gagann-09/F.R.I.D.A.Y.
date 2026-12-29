"""Exact answers for plain arithmetic, so the model never guesses it."""
import ast
import operator
import re

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg}
WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def value(node):
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](value(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        a, b = value(node.left), value(node.right)
        if isinstance(node.op, ast.Pow) and (abs(a) > 1000 or abs(b) > 20):
            raise ValueError("too large")
        return OPS[type(node.op)](a, b)
    raise ValueError("not arithmetic")


def solve(question):
    """Return the answer as text, or None if this is not plain arithmetic."""
    q = question.lower().strip().rstrip("?.!= ")
    q = re.sub(r"^(hey |ok |friday,? )*(what is|what's|calculate|compute|how much is)\s+", "", q)
    q = re.sub(r"(?<=\d),(?=\d{2,3}\b)", "", q)
    for n, word in enumerate(WORDS):
        q = re.sub(rf"\b{word}\b", str(n), q)
    for pattern, symbol in [(r"(%|\bpercent) of\b", "/100*"), (r"\bplus\b", "+"), (r"\bminus\b", "-"),
                            (r"\b(times|multiplied by|into)\b|×|(?<=\d)\s*x\s*(?=\d)", "*"),
                            (r"\b(divided by|over)\b|÷", "/"), (r"\bsquared\b", "**2"),
                            (r"\bto the power( of)?\b|\^", "**")]:
        q = re.sub(pattern, symbol, q)
    if len(q) > 80 or not re.fullmatch(r"[\d\s.+\-*/()]+", q) or not re.search(r"\d\s*\)?\s*[+\-*/]", q):
        return None
    try:
        result = value(ast.parse(q.strip(), mode="eval").body)
    except ZeroDivisionError:
        return "You can't divide by zero."
    except (SyntaxError, ValueError, OverflowError):
        return None
    if isinstance(result, float):
        result = int(result) if result.is_integer() else round(result, 6)
    return f"The answer is {result}."
