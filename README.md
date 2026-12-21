# Darija — Lougha dyalna (mini-langage + compilateur) — L3 Compilation

Langage de programmation en darija : mots-clés définis dans `darija/config.py`.

## Lancer
    pip install -r requirements.txt
    python tests.py        # tests valides / invalides
    python app.py          # interface web : http://localhost:5000

## Docker
    docker build -t darija .
    docker run -p 5000:5000 darija

## Structure
    darija/config.py     langage : mots-clés (RÔLE -> mot darija), opérateurs, séparateurs
    darija/lexer.py      analyse lexicale (regex à groupes nommés, comme TP 5)
    darija/parser.py     analyse syntaxique (descente récursive)
    darija/semantic.py   analyse sémantique (table des symboles, types)
    darija/compiler.py   enchaîne les 3 phases -> analyze(source)
    darija/examples.py   programmes valides / invalides
    GRAMMAIRE.md         documentation du langage + grammaire EBNF
    app.py + static/index.html   application web
    tests.py             tests
