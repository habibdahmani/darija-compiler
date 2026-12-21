VALID_EXAMPLES = {
    "Hsab (calcul)": """darija Hsab;
dir a: numero = 7;
dir b: numero_fasila = 2.5;
dir natija: numero_fasila;
natija = (a + 3) * b - a / 2;
wrili "natija = ", natija;
""",
    "Tkerrar (boucle madam)": """darija Tkerrar;
dir n: numero = 3;
madam (n > 0) {
    wrili n;
    n = n - 1;
}
""",
    "Ida / sinon (condition)": """darija Note;
dir note: numero_fasila = 14.5;
ida (note >= 10 w note <= 20) {
    wrili "najah";
} sinon {
    wrili "rasseb";
}
""",
    "Salam (lecture aqra)": """darija Salam;
dir smiya: ktiba;
aqra smiya;
wrili "Salam " + smiya;
""",
}

INVALID_EXAMPLES = {
    "Ghalat lexical": """darija TestLex;
dir x: numero = 12abc;
wrili x @;
""",
    "Ghalat syntaxe (; nsit)": """darija TestSyn;
dir x: numero = 5
wrili x;
""",
    "Ghalat syntaxe ({ ma tsedatch)": """darija TestBloc;
dir x: numero = 1;
madam (x < 3) {
    x = x + 1;
""",
    "Ghalat sémantique (type)": """darija TestSem;
dir x: numero = "texte";
wrili x;
""",
    "Ghalat sémantique (variable)": """darija TestVar;
y = 3;
wrili y;
""",
    "Ghalat sémantique (condition)": """darija TestCond;
dir x: numero = 1;
ida (x) { wrili x; }
""",
}


def get_examples():
    return {"valid": VALID_EXAMPLES, "invalid": INVALID_EXAMPLES}
