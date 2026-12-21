from dataclasses import dataclass, field, fields, is_dataclass
from typing import Any, List, Optional


@dataclass
class Node:
    line: int
    col: int


@dataclass
class Program(Node):
    name: str
    body: List[Any] = field(default_factory=list)


@dataclass
class Decl(Node):
    name: str
    type_: str
    init: Optional[Any] = None


@dataclass
class Assign(Node):
    name: str
    expr: Any


@dataclass
class Read(Node):
    name: str


@dataclass
class Print(Node):
    exprs: List[Any]


@dataclass
class If(Node):
    cond: Any
    then: Any
    else_: Optional[Any] = None


@dataclass
class While(Node):
    cond: Any
    body: Any


@dataclass
class Block(Node):
    stmts: List[Any] = field(default_factory=list)


@dataclass
class BinOp(Node):
    op: str
    left: Any
    right: Any


@dataclass
class UnOp(Node):
    op: str
    operand: Any


@dataclass
class Literal(Node):
    type_: str
    value: Any


@dataclass
class Var(Node):
    name: str


def dump(node, indent=0) -> str:
    pad = "  " * indent
    if isinstance(node, list):
        parts = []
        for item in node:
            parts.append(dump(item, indent))
        return "".join(parts)

    if not is_dataclass(node):
        return f"{pad}{node!r}\n"

    simple = []
    for f in fields(node):
        val = getattr(node, f.name)
        if f.name in ("line", "col"):
            continue
        if not is_dataclass(val) and not isinstance(val, list):
            simple.append(f"{f.name}={val!r}")

    header = f"{pad}{type(node).__name__}({', '.join(simple)})\n"
    children_out = []

    for f in fields(node):
        val = getattr(node, f.name)
        if val is None or f.name in ("line", "col"):
            continue
        if is_dataclass(val) or isinstance(val, list):
            if isinstance(val, list) and len(val) == 0:
                continue
            children_out.append(f"{pad}  .{f.name}:\n" + dump(val, indent + 2))

    return header + "".join(children_out)