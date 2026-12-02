"""flag module-level statements that, at import, read (directly or through module functions they call) a global that a
LATER module-level statement reassigns: the statement keeps the old value (2.16's LYRIC_RGBA bug, run 110407)

usage: python tools/checks/late_reads.py <module.py>
"""
import ast, sys
path = sys.argv[1]
src = open(path, encoding='utf-8').read()
tree = ast.parse(src)
funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
assigns = {}
for node in tree.body:
    tg = []
    if isinstance(node, ast.Assign): tg = node.targets
    elif isinstance(node, (ast.AugAssign, ast.AnnAssign)): tg = [node.target]
    elif isinstance(node, ast.FunctionDef): assigns.setdefault(node.name, []).append(node.lineno)
    for t in tg:
        for n in ast.walk(t):
            if isinstance(n, ast.Name): assigns.setdefault(n.id, []).append(node.lineno)

def reads(nodes, seen):
    out = set()
    for e in nodes:
        for n in ast.walk(e):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                out.add(n.id)
                if n.id in funcs and n.id not in seen:
                    seen.add(n.id)
                    out |= reads(funcs[n.id].body, seen)
    return out

def import_time(node):
    if isinstance(node, ast.FunctionDef):
        return [*node.args.defaults, *[d for d in node.args.kw_defaults if d], *node.decorator_list]
    if isinstance(node, ast.ClassDef):
        return node.decorator_list
    return [node]

bad = 0
for node in tree.body:
    ev = import_time(node)
    # only follow calls: a bare reference to a function isn't evaluated
    calls = set()
    for e in ev:
        for n in ast.walk(e):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in funcs:
                calls.add(n.func.id)
    direct = set()
    for e in ev:
        for n in ast.walk(e):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                direct.add(n.id)
    via = reads([funcs[c] for c in calls], set(calls)) if calls else set()
    for g in sorted(direct | via):
        later = [l for l in assigns.get(g, []) if l > node.lineno and not isinstance(funcs.get(g), ast.FunctionDef)]
        if later:
            bad += 1
            print(f'line {node.lineno}: reads {g} ({"direct" if g in direct else "via " + ",".join(sorted(calls))}); reassigned later at {later}')
print('flags:', bad)
