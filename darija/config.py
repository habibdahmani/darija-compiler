LANGUAGE_NAME = "Darija"
FILE_EXTENSION = ".darija"
COMMENT_START = "//"
STRING_QUOTE = '"'

KEYWORDS = {
    "PROGRAM": "darija",
    "VAR": "dir",
    "INT": "numero",
    "FLOAT": "numero_fasila",
    "BOOL": "ih_wla_lala",
    "STRING": "ktiba",
    "IF": "ida",
    "ELSE": "sinon",
    "WHILE": "madam",
    "READ": "aqra",
    "PRINT": "wrili",
    "TRUE": "ih",
    "FALSE": "lala",
    "AND": "w",
    "OR": "wla",
    "NOT": "machi",
}

OPERATORS = {
    "ASSIGN": "=",
    "PLUS": "+",
    "MINUS": "-",
    "MUL": "*",
    "DIV": "/",
    "MOD": "%",
    "EQ": "==",
    "NE": "!=",
    "LT": "<",
    "GT": ">",
    "LE": "<=",
    "GE": ">=",
}

SEPARATORS = {
    "SEMI": ";",
    "COLON": ":",
    "COMMA": ",",
    "LPAREN": "(",
    "RPAREN": ")",
    "LBRACE": "{",
    "RBRACE": "}",
}

MAX_IDENTIFIER_LENGTH = 32

TYPE_OF_KEYWORD = {"INT": "int", "FLOAT": "float", "BOOL": "bool", "STRING": "string"}
TYPE_NAME = {"int": KEYWORDS["INT"], "float": KEYWORDS["FLOAT"],
             "bool": KEYWORDS["BOOL"], "string": KEYWORDS["STRING"]}
KEYWORD_BY_WORD = {w: k for k, w in KEYWORDS.items()}
SYMBOL_OF = {**KEYWORDS, **OPERATORS, **SEPARATORS}


def render(template):
    resultat = template
    for nom, texte in SYMBOL_OF.items():
        resultat = resultat.replace(f"<<{nom}>>", texte)
    return resultat


def _validate():
    mots = list(KEYWORDS.values())
    if len(set(mots)) != len(mots):
        raise ValueError("Mots-clés dupliqués dans config.py")

    symboles = list(OPERATORS.values()) + list(SEPARATORS.values())
    if len(set(symboles)) != len(symboles):
        raise ValueError("Opérateurs ou séparateurs dupliqués dans config.py")

    for mot in mots:
        if not mot.isidentifier():
            raise ValueError(f"Mot-clé invalide: {mot!r}")


_validate()