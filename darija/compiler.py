from .ast_nodes import dump
from .lexer import tokenize
from .parser import parse
from .semantic import analyze_semantics


def _phase_status(errs, skipped=False):
    if skipped:
        return "skipped"
    nb_errors = 0
    for err in errs:
        if err.severity == "error":
            nb_errors += 1
    if nb_errors == 0:
        return "ok"
    return f"{nb_errors} error(s)"


def analyze(source: str) -> dict:
    tokens, lex_errors = tokenize(source)

    if lex_errors:
        tree = None
        syn_errors = []
    else:
        tree, syn_errors = parse(tokens)

    sem_errors = []
    symbols = []
    if not lex_errors and not syn_errors:
        sem_errors, symbols = analyze_semantics(tree)

    blocked = bool(lex_errors or syn_errors)
    all_diags = lex_errors + syn_errors + sem_errors
    diagnostics = sorted(all_diags, key=lambda d: (d.line, d.col))

    token_list = []
    for tok in tokens:
        if tok.kind != "EOF":
            token_list.append(tok.to_dict())

    symbol_list = []
    for sym in symbols:
        symbol_list.append({
            "name": sym.name,
            "type": sym.type_,
            "line": sym.line,
            "scope": sym.scope,
        })

    ast_text = ""
    if not lex_errors and not syn_errors:
        ast_text = dump(tree)

    has_error = False
    for diag in diagnostics:
        if diag.severity == "error":
            has_error = True
            break

    return {
        "tokens": token_list,
        "diagnostics": [d.to_dict() for d in diagnostics],
        "status": {
            "lexical": _phase_status(lex_errors),
            "syntax": _phase_status(syn_errors, skipped=bool(lex_errors)),
            "semantic": _phase_status(sem_errors, skipped=blocked),
        },
        "symbols": symbol_list,
        "ast": ast_text,
        "success": not has_error,
    }