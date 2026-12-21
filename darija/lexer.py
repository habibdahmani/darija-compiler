"""Analyse lexicale — même méthode que TP 5 : une expression régulière à groupes nommés,
appliquée avec TOKEN_RE.match(source, position) pour avancer de gauche à droite."""
import re
from dataclasses import dataclass
from typing import Any

from . import config as C
from .errors import Diagnostic


@dataclass
class Token:
    kind: str
    category: str
    lexeme: str
    line: int
    col: int
    value: Any = None

    def to_dict(self):
        return {"kind": self.kind, "category": self.category,
                "lexeme": self.lexeme, "line": self.line, "col": self.col}


def _alternance(symboles):
    """Opérateurs les plus longs d'abord (== avant =), comme dans le TP."""
    return "|".join(re.escape(s) for s in sorted(symboles, key=len, reverse=True))


_Q = re.escape(C.STRING_QUOTE)
TOKEN_RE = re.compile(
    r"(?P<ESPACES>[ \t\r]+)"
    r"|(?P<COMMENTAIRE>" + re.escape(C.COMMENT_START) + r"[^\n]*)"
    r"|(?P<NL>\n)"
    r"|(?P<CHAINE>" + _Q + r"(?:[^" + _Q + r"\\\n]|\\.)*" + _Q + ")"
    r"|(?P<NOMBRE_INVALIDE>[0-9]+(?:\.[0-9]+)?[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<REEL>[0-9]+\.[0-9]+)"
    r"|(?P<ENTIER>[0-9]+)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<OPERATEUR>" + _alternance(C.OPERATORS.values()) + ")"
    r"|(?P<SEPARATEUR>" + _alternance(C.SEPARATORS.values()) + ")"
)

KIND_OF_SYMBOL = {s: k for k, s in {**C.OPERATORS, **C.SEPARATORS}.items()}
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\", "'": "'"}


def tokenize(src: str):
    tokens, errors = [], []
    pos, ligne, colonne = 0, 1, 1

    def erreur(msg, l, c):
        errors.append(Diagnostic("lexical", "error", msg, l, c))

    while pos < len(src):
        m = TOKEN_RE.match(src, pos)

        if m is None:  # aucune règle ne correspond
            car = src[pos]
            if car == C.STRING_QUOTE:  # guillemet sans fermeture : on saute la fin de la ligne
                fin = src.find("\n", pos)
                fin = len(src) if fin == -1 else fin
                erreur('Ktiba ma tsakretch (nsit l-guillemet ")', ligne, colonne)
                colonne += fin - pos
                pos = fin
                continue
            erreur(f"7arf ma yetqbelch '{car}'", ligne, colonne)
            pos += 1
            colonne += 1
            continue

        groupe, lexeme = m.lastgroup, m.group()
        debut_l, debut_c = ligne, colonne

        if groupe == "NOMBRE_INVALIDE":
            erreur(f"Raqm wla asm ghalet '{lexeme}'", debut_l, debut_c)
        elif groupe == "IDENT":
            if lexeme in C.KEYWORD_BY_WORD:
                tokens.append(Token(C.KEYWORD_BY_WORD[lexeme], "KEYWORD", lexeme, debut_l, debut_c))
            else:
                if len(lexeme) > C.MAX_IDENTIFIER_LENGTH:
                    erreur(f"Asm twil bezzef (l-max {C.MAX_IDENTIFIER_LENGTH} 7arf)", debut_l, debut_c)
                tokens.append(Token("ID", "IDENTIFIER", lexeme, debut_l, debut_c))
        elif groupe == "ENTIER":
            tokens.append(Token("INT_LIT", "INTEGER", lexeme, debut_l, debut_c, int(lexeme)))
        elif groupe == "REEL":
            tokens.append(Token("FLOAT_LIT", "FLOAT", lexeme, debut_l, debut_c, float(lexeme)))
        elif groupe == "CHAINE":
            valeur, i = [], 1
            while i < len(lexeme) - 1:
                if lexeme[i] == "\\":
                    e = lexeme[i + 1]
                    if e not in ESCAPES:
                        erreur(f"Rmz ma n3arfouch mor '\\' : '\\{e}'", debut_l, debut_c + i)
                    valeur.append(ESCAPES.get(e, e))
                    i += 2
                else:
                    valeur.append(lexeme[i])
                    i += 1
            tokens.append(Token("STRING_LIT", "STRING", lexeme, debut_l, debut_c, "".join(valeur)))
        elif groupe == "OPERATEUR":
            tokens.append(Token(KIND_OF_SYMBOL[lexeme], "OPERATOR", lexeme, debut_l, debut_c))
        elif groupe == "SEPARATEUR":
            tokens.append(Token(KIND_OF_SYMBOL[lexeme], "SEPARATOR", lexeme, debut_l, debut_c))
        # ESPACES, COMMENTAIRE, NL : ignorés

        if groupe == "NL":
            ligne, colonne = ligne + 1, 1
        else:
            colonne += len(lexeme)
        pos = m.end()

    tokens.append(Token("EOF", "EOF", "", ligne, colonne))
    return tokens, errors
