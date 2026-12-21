from dataclasses import dataclass
from typing import Dict, List, Optional

from . import ast_nodes as A
from . import config as C
from .errors import Diagnostic

NUMERIC = ("int", "float")


def nt(t):
    """Nom du type en darija (int -> numero) pour les messages."""
    return C.TYPE_NAME.get(t, t)


@dataclass
class Symbol:
    name: str
    type_: str
    line: int
    scope: int
    initialized: bool = False
    used: bool = False


class Analyzer:
    def __init__(self):
        self.scopes: List[Dict[str, Symbol]] = [{}]
        self.errors: List[Diagnostic] = []
        self.symbols: List[Symbol] = []

    def report(self, msg, node, severity="error"):
        self.errors.append(Diagnostic("semantic", severity, msg, node.line, node.col))

    def lookup(self, name) -> Optional[Symbol]:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def push(self):
        self.scopes.append({})

    def pop(self):
        for sym in self.scopes.pop().values():
            if not sym.used:
                self.errors.append(
                    Diagnostic(
                        "semantic",
                        "warning",
                        f"L-moutaghayir '{sym.name}' t3arraf bsh ma stakhdemnahch",
                        sym.line,
                        1,
                    )
                )

    @staticmethod
    def compatible(target: str, value: str) -> bool:
        if target == value:
            return True
        if target == "float" and value == "int":
            return True
        return False

    def analyze(self, prog: A.Program):
        for s in prog.body:
            self.stmt(s)
        self.pop()
        return self.errors, self.symbols

    def stmt(self, n):
        method = getattr(self, "s_" + type(n).__name__)
        return method(n)

    def s_Decl(self, n: A.Decl):
        if n.name in self.scopes[-1]:
            first = self.scopes[-1][n.name]
            self.report(
                f"L-moutaghayir '{n.name}' t3arraf deja f had l-bloc (ster {first.line})",
                n,
            )
        sym = Symbol(n.name, n.type_, n.line, len(self.scopes) - 1)
        if n.init is not None:
            t = self.expr(n.init)
            if t and not self.compatible(n.type_, t):
                self.report(
                    f"Matqdrch t3amar '{n.name}' (noo3 {nt(n.type_)}) b qima men noo3 {nt(t)}",
                    n.init,
                )
            sym.initialized = True
        self.scopes[-1][n.name] = sym
        self.symbols.append(sym)

    def s_Assign(self, n: A.Assign):
        sym = self.lookup(n.name)
        t = self.expr(n.expr)
        if sym is None:
            self.report(f"L-moutaghayir '{n.name}' makanch m3arraf", n)
            return
        if t and not self.compatible(sym.type_, t):
            self.report(
                f"Noo3 ghalet: matqdrch tdir {nt(t)} f '{n.name}' (noo3 {nt(sym.type_)})",
                n,
            )
        sym.initialized = True

    def s_Read(self, n: A.Read):
        sym = self.lookup(n.name)
        if sym is None:
            self.report(f"L-moutaghayir '{n.name}' makanch m3arraf", n)
            return
        sym.initialized = True

    def s_Print(self, n: A.Print):
        for e in n.exprs:
            self.expr(e)

    def condition(self, e):
        t = self.expr(e)
        if t and t != "bool":
            self.report(f"L-charț lazem ykoun {nt('bool')}, machi {nt(t)}", e)

    def s_If(self, n: A.If):
        self.condition(n.cond)
        self.stmt(n.then)
        if n.else_:
            self.stmt(n.else_)

    def s_While(self, n: A.While):
        self.condition(n.cond)
        self.stmt(n.body)

    def s_Block(self, n: A.Block):
        self.push()
        for s in n.stmts:
            self.stmt(s)
        self.pop()

    def expr(self, n) -> Optional[str]:
        method = getattr(self, "e_" + type(n).__name__)
        return method(n)

    def e_Literal(self, n):
        return n.type_

    def e_Var(self, n: A.Var):
        sym = self.lookup(n.name)
        if sym is None:
            self.report(f"L-moutaghayir '{n.name}' makanch m3arraf", n)
            return None
        sym.used = True
        if not sym.initialized:
            self.report(
                f"L-moutaghayir '{n.name}' stakhdemtou qbel ma t3tih qima",
                n,
                "warning",
            )
        return sym.type_

    def e_UnOp(self, n: A.UnOp):
        t = self.expr(n.operand)
        if t is None:
            return None
        if n.op == "MINUS":
            if t in NUMERIC:
                return t
            self.report(f"3amaliya ghalta: '-' ma tkhdemch m3a {nt(t)}", n)
            return None
        if t == "bool":
            return "bool"
        self.report(f"3amaliya ghalta: '{C.KEYWORDS['NOT']}' lazem {nt('bool')}, machi {nt(t)}", n)
        return None

    def e_BinOp(self, n: A.BinOp):
        lt = self.expr(n.left)
        rt = self.expr(n.right)
        if lt is None or rt is None:
            return None

        op = n.op
        sym = C.SYMBOL_OF[n.op]

        def bad(extra=""):
            self.report(
                f"3amaliya ghalta: '{sym}' ma tkhdemch binat {nt(lt)} w {nt(rt)}{extra}",
                n,
            )
            return None

        if op in ("MINUS", "MUL", "DIV", "MOD", "PLUS"):
            if op == "PLUS" and lt == rt == "string":
                return "string"
            if lt in NUMERIC and rt in NUMERIC:
                if op in ("DIV", "MOD") and isinstance(n.right, A.Literal) and n.right.value == 0:
                    self.report("9asma 3la zero", n.right)
                    return None
                if op == "MOD":
                    if lt == "int" and rt == "int":
                        return "int"
                    return bad(f" (ghir {nt('int')} % {nt('int')})")
                if "float" in (lt, rt):
                    return "float"
                return "int"
            if op == "PLUS" and ("string" in (lt, rt)):
                return bad(f" ({nt('string')} tjma3ha ghir m3a {nt('string')} okhra)")
            return bad()

        if op in ("LT", "GT", "LE", "GE"):
            if lt in NUMERIC and rt in NUMERIC:
                return "bool"
            return bad()

        if op in ("EQ", "NE"):
            if (lt in NUMERIC and rt in NUMERIC) or lt == rt:
                return "bool"
            return bad()

        if op in ("AND", "OR"):
            if lt == "bool" and rt == "bool":
                return "bool"
            return bad()

        return bad()


def analyze_semantics(tree: A.Program):
    a = Analyzer()
    errors, symbols = a.analyze(tree)
    return errors, symbols