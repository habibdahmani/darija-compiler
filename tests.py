"""Lancer :  python tests.py   (exécute tous les cas valides et invalides)"""
from darija import analyze
from darija.examples import VALID_EXAMPLES, INVALID_EXAMPLES

PHASE_ATTENDUE = {
    "Ghalat lexical": "lexical",
    "Ghalat syntaxe (; nsit)": "syntax",
    "Ghalat syntaxe ({ ma tsedatch)": "syntax",
    "Ghalat sémantique (type)": "semantic",
    "Ghalat sémantique (variable)": "semantic",
    "Ghalat sémantique (condition)": "semantic",
}

reussis = total = 0
for nom, src in VALID_EXAMPLES.items():
    r = analyze(src)
    total += 1
    reussis += r["success"]
    print(f"[{'PASS' if r['success'] else 'FAIL'}] valide   : {nom}")

for nom, src in INVALID_EXAMPLES.items():
    r = analyze(src)
    phases = {d["phase"] for d in r["diagnostics"] if d["severity"] == "error"}
    ok = PHASE_ATTENDUE[nom] in phases
    total += 1
    reussis += ok
    print(f"[{'PASS' if ok else 'FAIL'}] invalide : {nom}")
    for d in r["diagnostics"]:
        print(f"           L{d['line']}:C{d['col']} ({d['phase']}) {d['message']}")

print(f"\nRésultat : {reussis}/{total} tests réussis")
