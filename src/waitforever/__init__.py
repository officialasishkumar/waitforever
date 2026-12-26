"""Find network calls in Python source that can wait for ever because no timeout is given."""
import ast

VERBS = {"get", "post", "put", "patch", "delete", "head", "options", "request"}
# dotted name -> position of the timeout argument (0-based), or None when it is keyword only
CALLS = {f"requests.{v}": None for v in VERBS} | {
    "urllib.request.urlopen": 2, "http.client.HTTPConnection": 2, "http.client.HTTPSConnection": 2,
    "socket.create_connection": 1, "smtplib.SMTP": 3, "smtplib.SMTP_SSL": 3, "ftplib.FTP": 4, "poplib.POP3": 2, "telnetlib.Telnet": 2}
SESSIONS = {"requests.Session", "requests.session", "requests.sessions.Session"}


def names(tree):
    """local name -> dotted name, from the imports of a module"""
    out = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                out[a.asname or a.name.split(".")[0]] = a.name if a.asname else a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            for a in n.names:
                out[a.asname or a.name] = f"{n.module}.{a.name}"
    return out


def dotted(node, imp):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name) or node.id not in imp:
        return None
    return ".".join([imp[node.id], *reversed(parts)])


def scan(source):
    """Every known network call: (line, function, verdict). Verdict is set, none (timeout=None) or missing.

    Calls that pass **kwargs or *args are 'unclear': the timeout may be in there.
    """
    tree = ast.parse(source)
    imp = names(tree)
    if not any(v.split(".")[0] in {"requests", "urllib", "http", "socket", "smtplib", "ftplib", "poplib", "telnetlib"} for v in imp.values()):
        return []
    if any(isinstance(n, ast.Call) and (dotted(n.func, imp) == "socket.setdefaulttimeout") for n in ast.walk(tree)):
        return []
    sess, out = set(), []
    key = lambda t: t.id if isinstance(t, ast.Name) else ("self." + t.attr if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self" else None)
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and dotted(n.value.func, imp) in SESSIONS:
            sess |= {key(t) for t in n.targets}
        elif isinstance(n, ast.With):
            sess |= {key(i.optional_vars) for i in n.items if i.optional_vars is not None and isinstance(i.context_expr, ast.Call) and dotted(i.context_expr.func, imp) in SESSIONS}
    sess.discard(None)
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        name = dotted(n.func, imp)
        pos = CALLS.get(name)
        if name not in CALLS:
            if isinstance(n.func, ast.Attribute) and n.func.attr in VERBS and key(n.func.value) in sess:
                name, pos = "Session." + n.func.attr, None
            else:
                continue
        kw = {k.arg: k.value for k in n.keywords}
        if "timeout" in kw:
            v = "none" if isinstance(kw["timeout"], ast.Constant) and kw["timeout"].value is None else "set"
        elif None in kw or any(isinstance(a, ast.Starred) for a in n.args):
            v = "unclear"
        else:
            v = "set" if pos is not None and len(n.args) > pos else "missing"
        out.append((n.lineno, name, v))
    return out
