from typing import List

from . import ast_nodes as A
from . import config as C
from .errors import Diagnostic
from .lexer import Token


class ParseError(Exception):
    pass


STATEMENT_START = {"VAR", "READ", "PRINT", "IF", "WHILE", "LBRACE"}
TYPE_KINDS = set(C.TYPE_OF_KEYWORD)
COMPARISON = {"EQ", "NE", "LT", "GT", "LE", "GE"}

_FRIENDLY = {
    "ID": "asm",
    "INT_LIT": "raqm s7i7",
    "FLOAT_LIT": "raqm b l-fasila",
    "STRING_LIT": "ktiba",
    "EOF": "akher l-fichier",
}


def show(kind: str) -> str:
    if kind in _FRIENDLY:
        return _FRIENDLY[kind]
    return f"'{C.SYMBOL_OF.get(kind, kind)}'"


class Parser:
    def __init__(self, tokens: List[Token]):
        self.toks = tokens
        self.pos = 0
        self.errors: List[Diagnostic] = []

    @property
    def cur(self) -> Token:
        return self.toks[self.pos]

    def prev(self) -> Token:
        return self.toks[self.pos - 1]

    def check(self, *kinds) -> bool:
        return self.cur.kind in kinds

    def advance(self) -> Token:
        t = self.cur
        if t.kind != "EOF":
            self.pos += 1
        return t

    def error(self, msg: str, tok: Token = None):
        if tok is None:
            tok = self.cur
        self.errors.append(Diagnostic("syntax", "error", msg, tok.line, tok.col))
        raise ParseError()

    def found(self) -> str:
        t = self.cur
        if t.kind == "EOF":
            return "akher l-fichier"
        return f"'{t.lexeme}'"

    def expect(self, kind: str, context: str = "") -> Token:
        if self.check(kind):
            return self.advance()

        where = f" {context}" if context else ""
        if kind in ("SEMI", "RPAREN", "RBRACE") and self.pos > 0:
            p = self.prev()
            self.errors.append(
                Diagnostic(
                    "syntax",
                    "error",
                    f"Kont nestenna {show(kind)}{where}, bsh lgit {self.found()}",
                    p.line,
                    p.col + len(p.lexeme),
                )
            )
            raise ParseError()

        self.error(f"Kont nestenna {show(kind)}{where}, bsh lgit {self.found()}")

    def synchronize(self):
        while not self.check("EOF"):
            if self.pos > 0 and self.prev().kind == "SEMI":
                return
            if self.cur.kind in STATEMENT_START or self.check("RBRACE"):
                return
            self.advance()

    def parse_program(self) -> A.Program:
        first = self.cur
        try:
            self.expect("PROGRAM", "f bdayet l-programme")
            name = self.expect("ID", "ka asm l-programme").lexeme
            self.expect("SEMI", "mor asm l-programme")
        except ParseError:
            name = "?"
            self.synchronize()

        prog = A.Program(first.line, first.col, name)
        while not self.check("EOF"):
            start = self.pos
            try:
                prog.body.append(self.statement())
            except ParseError:
                self.synchronize()
                if self.pos == start:
                    self.advance()
        return prog

    def statement(self):
        t = self.cur
        k = t.kind
        if k == "VAR":
            return self.declaration()
        if k == "ID":
            return self.assignment()
        if k == "READ":
            return self.read_stmt()
        if k == "PRINT":
            return self.print_stmt()
        if k == "IF":
            return self.if_stmt()
        if k == "WHILE":
            return self.while_stmt()
        if k == "LBRACE":
            return self.block()
        if k == "ELSE":
            self.error(f"'{t.lexeme}' bla '{C.KEYWORDS['IF']}'")
        if k == "RBRACE":
            self.error(f"'{t.lexeme}' zayda (makach bloc mahloul)")
        self.error(f"Lgit {self.found()}, w kont nestenna instruction")

    def declaration(self):
        t = self.advance()
        name = self.expect("ID", f"mor '{C.KEYWORDS['VAR']}'").lexeme
        self.expect("COLON", "mor asm l-moutaghayir")
        if not self.check(*TYPE_KINDS):
            allowed = ", ".join(C.KEYWORDS[k] for k in C.TYPE_OF_KEYWORD)
            self.error(f"Kont nestenna noo3 ({allowed}), bsh lgit {self.found()}")
        type_ = C.TYPE_OF_KEYWORD[self.advance().kind]
        init = None
        if self.check("ASSIGN"):
            self.advance()
            init = self.expression()
        self.expect("SEMI", "f akher t3arif l-moutaghayir")
        return A.Decl(t.line, t.col, name, type_, init)

    def assignment(self):
        t = self.advance()
        self.expect("ASSIGN", f"mor '{t.lexeme}' (affectation)")
        e = self.expression()
        self.expect("SEMI", "f akher l-affectation")
        return A.Assign(t.line, t.col, t.lexeme, e)

    def read_stmt(self):
        t = self.advance()
        name = self.expect("ID", f"mor '{C.KEYWORDS['READ']}'").lexeme
        self.expect("SEMI", f"f akher {C.KEYWORDS['READ']}")
        return A.Read(t.line, t.col, name)

    def print_stmt(self):
        t = self.advance()
        exprs = [self.expression()]
        while self.check("COMMA"):
            self.advance()
            exprs.append(self.expression())
        self.expect("SEMI", f"f akher {C.KEYWORDS['PRINT']}")
        return A.Print(t.line, t.col, exprs)

    def if_stmt(self):
        t = self.advance()
        self.expect("LPAREN", f"mor '{C.KEYWORDS['IF']}'")
        cond = self.expression()
        self.expect("RPAREN", "mor l-charț")
        then = self.block()
        else_ = None
        if self.check("ELSE"):
            self.advance()
            if self.check("IF"):
                else_ = self.if_stmt()
            else:
                else_ = self.block()
        return A.If(t.line, t.col, cond, then, else_)

    def while_stmt(self):
        t = self.advance()
        self.expect("LPAREN", f"mor '{C.KEYWORDS['WHILE']}'")
        cond = self.expression()
        self.expect("RPAREN", "mor l-charț")
        return A.While(t.line, t.col, cond, self.block())

    def block(self):
        t = self.expect("LBRACE", "bach tehel bloc")
        blk = A.Block(t.line, t.col)
        while not self.check("RBRACE", "EOF"):
            start = self.pos
            try:
                blk.stmts.append(self.statement())
            except ParseError:
                self.synchronize()
                if self.pos == start and not self.check("RBRACE"):
                    self.advance()
        if self.check("EOF"):
            self.errors.append(
                Diagnostic(
                    "syntax",
                    "error",
                    f"Bloc li hlitou f l-ster {t.line} mazal ma tsakkerch (nsit '{C.SEPARATORS['RBRACE']}')",
                    t.line,
                    t.col,
                )
            )
            raise ParseError()
        self.advance()
        return blk

    def expression(self):
        return self.or_expr()

    def _binary(self, sub, kinds):
        left = sub()
        while self.check(*kinds):
            op = self.advance()
            left = A.BinOp(op.line, op.col, op.kind, left, sub())
        return left

    def or_expr(self):
        return self._binary(self.and_expr, ("OR",))

    def and_expr(self):
        return self._binary(self.not_expr, ("AND",))

    def not_expr(self):
        if self.check("NOT"):
            t = self.advance()
            return A.UnOp(t.line, t.col, "NOT", self.not_expr())
        return self.comparison()

    def comparison(self):
        left = self.additive()
        if self.check(*COMPARISON):
            op = self.advance()
            left = A.BinOp(op.line, op.col, op.kind, left, self.additive())
            if self.check(*COMPARISON):
                self.error(
                    f"Matqdrch tdir comparaisons wra b3adhom, khdem '{C.KEYWORDS['AND']}' bach tjma3hom"
                )
        return left

    def additive(self):
        return self._binary(self.term, ("PLUS", "MINUS"))

    def term(self):
        return self._binary(self.unary, ("MUL", "DIV", "MOD"))

    def unary(self):
        if self.check("MINUS"):
            t = self.advance()
            return A.UnOp(t.line, t.col, "MINUS", self.unary())
        return self.primary()

    def primary(self):
        t = self.cur
        k = t.kind
        if k == "INT_LIT":
            self.advance()
            return A.Literal(t.line, t.col, "int", t.value)
        if k == "FLOAT_LIT":
            self.advance()
            return A.Literal(t.line, t.col, "float", t.value)
        if k == "STRING_LIT":
            self.advance()
            return A.Literal(t.line, t.col, "string", t.value)
        if k in ("TRUE", "FALSE"):
            self.advance()
            return A.Literal(t.line, t.col, "bool", k == "TRUE")
        if k == "ID":
            self.advance()
            return A.Var(t.line, t.col, t.lexeme)
        if k == "LPAREN":
            self.advance()
            e = self.expression()
            self.expect("RPAREN", "bach tsakker l-qous")
            return e
        self.error(f"Kont nestenna ta3bir (qima, moutaghayir wla '('), bsh lgit {self.found()}")


def parse(tokens: List[Token]):
    p = Parser(tokens)
    tree = p.parse_program()
    return tree, p.errors