import re
def normalize_legible(code):
    KEYWORDS = {"if", "else", "for", "while", "return", "break", "continue"}
    TYPES = {"int", "float", "double", "char", "bool", "void", "string"}
    code = code.replace("\\n", "\n")

    code = re.sub(r"#.*", "", code)
    code = re.sub(r"//.*", "", code)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)

    code = re.sub(r"[ \t]+", " ", code)
    code = re.sub(r"\n\s*\n+", "\n", code)

    tokens = re.findall(
        r"[A-Za-z_][A-Za-z0-9_]*|\d+|==|!=|<=|>=|\+=|-=|\*=|/=|[%+\-*/<>=(){}\[\]:;,]",
        code
    )

    id_map = {}
    output = []

    for t in tokens:
        tl = t.lower()
        if tl in KEYWORDS:
            output.append(tl)
        elif tl in TYPES:
            output.append("TYPE")
        elif t.isdigit():
            output.append("NUM")
        elif re.match(r"[A-Za-z_][A-Za-z0-9_]*", t):
            if t not in id_map:
                id_map[t] = f"VAR{len(id_map)}"
            output.append(id_map[t])
        else:
            output.append(t)

    return output

def verdict(score):
    if score >= 0.75:
        return "HIGH PLAGIARISM DETECTED"
    if score >= 0.40:
        return "MODERATE PLAGIARISM DETECTED"
    if score >= 0.20:
        return "LOW PLAGIARISM DETECTED"
    return "NO SIGNIFICANT PLAGIARISM"
