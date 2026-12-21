"""Extract \cventry / \cvitem entries from the moderncv LaTeX CV into JSON (one-off helper)."""
import json, re, sys, pathlib

ACC = {"'": {"a":"á","e":"é","i":"í","o":"ó","u":"ú","A":"Á","E":"É","I":"Í","O":"Ó","U":"Ú"},
       "~": {"n":"ñ","N":"Ñ"}, '"': {"u":"ü","U":"Ü"}}

def delatex(s):
    s = re.sub(r"\\([\'~\"])\{?\\?([a-zA-Z])\}?", lambda m: ACC.get(m.group(1),{}).get(m.group(2), m.group(2)), s)
    s = re.sub(r"\\Colorhref\{([^}]*)\}\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(?:textbf|textit|normalfont|emph)\{", "{", s)
    s = s.replace("\\&", "&").replace("\\%", "%").replace("\\_", "_").replace("--", "–").replace("\\ldots", "…")
    s = s.replace("\\normalfont", "")
    s = re.sub(r"[{}]", "", s)
    s = s.replace("«", "").replace("»", "")
    return re.sub(r"\s+", " ", s).strip()

def args(text, i, n):
    out = []
    while len(out) < n:
        while i < len(text) and text[i] != "{":
            if text[i] not in " \n\t": return out, i
            i += 1
        if i >= len(text): break
        depth, j = 0, i
        while j < len(text):
            if text[j] == "{": depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0: break
            j += 1
        out.append(text[i+1:j]); i = j + 1
    return out, i

def parse(path):
    t = pathlib.Path(path).read_text(encoding="utf-8")
    t = "\n".join(l for l in t.splitlines() if not l.lstrip().startswith("%"))
    res, sect = [], None
    for m in re.finditer(r"\\(cventry|cvitem|subsection)", t):
        kind = m.group(1)
        a, _ = args(t, m.end(), 6 if kind == "cventry" else (2 if kind == "cvitem" else 1))
        a = [delatex(x) for x in a]
        if kind == "subsection": sect = a[0] if a else None; continue
        res.append({"kind": kind, "section": sect, "a": a})
    return res

if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]); out = {}
    for f in sorted(d.glob("*.tex")):
        out[f.stem] = parse(f)
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in out.items(): print(k, len(v))
