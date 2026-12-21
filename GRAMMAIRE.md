# Langage Darija — documentation et grammaire formelle

Extension des fichiers : `.darija` — commentaires : `// ...` — chaînes : `"..."` (échappements `\n \t \" \\`).

## Vocabulaire (défini dans `darija/config.py`)
| Rôle | Mot darija | Rôle | Mot darija |
|---|---|---|---|
| programme | `darija` | si / sinon | `ida` / `sinon` |
| déclaration | `dir` | tant que | `madam` |
| entier | `numero` | lire | `aqra` |
| réel | `numero_fasila` | écrire | `wrili` |
| booléen | `ih_wla_lala` | vrai / faux | `ih` / `lala` |
| chaîne | `ktiba` | et / ou / non | `w` / `wla` / `machi` |

Opérateurs : `+ - * / % == != < > <= >= =` — Séparateurs : `; : , ( ) { }`
Identifiant : `[A-Za-z_][A-Za-z0-9_]*` (32 caractères max).

## Grammaire (EBNF)
    programme   ::= "darija" ID ";" { instruction }
    instruction ::= declaration | affectation | lecture | ecriture | si | tantque | bloc
    declaration ::= "dir" ID ":" type [ "=" expression ] ";"
    type        ::= "numero" | "numero_fasila" | "ih_wla_lala" | "ktiba"
    affectation ::= ID "=" expression ";"
    lecture     ::= "aqra" ID ";"
    ecriture    ::= "wrili" expression { "," expression } ";"
    si          ::= "ida" "(" expression ")" bloc [ "sinon" ( si | bloc ) ]
    tantque     ::= "madam" "(" expression ")" bloc
    bloc        ::= "{" { instruction } "}"
    expression  ::= et { "wla" et }
    et          ::= non { "w" non }
    non         ::= "machi" non | comparaison
    comparaison ::= additif [ ("=="|"!="|"<"|">"|"<="|">=") additif ]
    additif     ::= terme { ("+"|"-") terme }
    terme       ::= unaire { ("*"|"/"|"%") unaire }
    unaire      ::= "-" unaire | primaire
    primaire    ::= ENTIER | REEL | CHAINE | "ih" | "lala" | ID | "(" expression ")"

## Règles sémantiques
- variable déclarée avant usage, une seule fois par portée (bloc) ;
- `numero_fasila` accepte un `numero` ; aucune autre conversion ;
- `+` : nombres, ou `ktiba + ktiba` ; `%` : seulement `numero % numero` ;
- conditions (`ida`, `madam`) de type `ih_wla_lala` ; `w`, `wla`, `machi` sur booléens ;
- division / modulo par la constante 0 interdits ;
- avertissements : variable jamais utilisée, variable utilisée avant d'avoir une valeur.
