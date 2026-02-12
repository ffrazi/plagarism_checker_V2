import re
import pandas as pd
import textwrap
from collections import Counter
from itertools import combinations

from tree_sitter import Parser
from tree_sitter_languages import get_language

# =========================
# CONFIG
# =========================

KEYWORDS = {
    # Common
    "if", "else", "for", "while", "return",
    "break", "continue", "class", "import",
    "from", "def", "lambda",

    # Java / C / C++
    "public", "private", "protected", "static", "final",
    "new", "this", "try", "catch", "throw", "throws",
    "switch", "case", "default", "do", "sizeof"
}

TYPES = {
    "int", "float", "double", "char", "bool",
    "void", "string", "str", "long", "short"
}

TOKEN_WEIGHT = 0.7
AST_WEIGHT = 0.3

# =========================
# LOAD DATA
# =========================

df = pd.read_csv("./trapping_rain_water.csv", engine="python")
df = df[["language", "code", "problemTitle"]].dropna().reset_index(drop=True)

# =========================
# TREE SITTER LANGUAGES
# =========================

PY_LANG = get_language("python")
JAVA_LANG = get_language("java")
CPP_LANG = get_language("cpp")
C_LANG = get_language("c")

def get_ts_language(lang: str):
    lang = str(lang).strip().lower()
    if lang == "python":
        return PY_LANG
    elif lang == "java":
        return JAVA_LANG
    elif lang in ("cpp", "c++"):
        return CPP_LANG
    elif lang == "c":
        return C_LANG
    return None

# =========================
# CLEAN CODE
# =========================

def clean_for_ts(code: str) -> str:
    if not isinstance(code, str):
        return ""
    code = code.encode("utf-8").decode("unicode_escape")
    return textwrap.dedent(code.strip())

# =========================
# AST EXTRACTION (DEPTH AWARE)
# =========================

def extract_ts_node_types(code: str, lang: str):
    ts_lang = get_ts_language(lang)
    if ts_lang is None:
        return []

    parser = Parser()
    parser.set_language(ts_lang)

    code = clean_for_ts(code)
    if not code:
        return []

    tree = parser.parse(bytes(code, "utf8"))
    root = tree.root_node

    if root.type == "ERROR":
        return []

    nodes = []
    stack = [(root, 0)]

    while stack:
        node, depth = stack.pop()
        if node.type != "ERROR":
            nodes.append(f"{node.type}@{depth}")
        for child in reversed(node.children):
            stack.append((child, depth + 1))

    return nodes

# =========================
# TOKEN NORMALIZATION
# =========================

def normalize_legible(code: str):
    if not isinstance(code, str):
        return []

    code = code.encode("utf-8").decode("unicode_escape")

    # Remove comments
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
    counter = 0
    norm = []

    for t in tokens:
        tl = t.lower()
        if tl in KEYWORDS:
            norm.append(tl)
        elif tl in TYPES:
            norm.append("TYPE")
        elif t.isdigit():
            norm.append("NUM")
        elif re.match(r"[A-Za-z_][A-Za-z0-9_]*", t):
            if t not in id_map:
                id_map[t] = f"VAR{counter}"
                counter += 1
            norm.append(id_map[t])
        else:
            norm.append(t)

    return norm

# =========================
# SIMILARITY METRICS
# =========================

def multiset_jaccard(a, b):
    A, B = Counter(a), Counter(b)
    intersection = sum((A & B).values())
    union = sum((A | B).values())
    return intersection / union if union else 0.0

def similarity_for_pair(tokens_a, tokens_b, ast_a, ast_b):
    token_sim = multiset_jaccard(tokens_a, tokens_b)

    if ast_a and ast_b:
        ast_sim = multiset_jaccard(ast_a, ast_b)
    else:
        ast_sim = 0.0

    plag = (TOKEN_WEIGHT * token_sim + AST_WEIGHT * ast_sim) * 100
    return round(token_sim, 3), round(ast_sim, 3), round(plag, 2)

# =========================
# PREPROCESS DATAFRAME
# =========================

df["norm_tokens"] = df["code"].apply(normalize_legible)
df["ast_nodes"] = df.apply(
    lambda r: extract_ts_node_types(r["code"], r["language"]), axis=1
)

print("AST success rate:", (df["ast_nodes"].apply(len) > 0).mean())

# =========================
# COMPARISONS
# =========================

def compare_all_pairs(df):
    results = []
    for i, j in combinations(df.index, 2):
        t_sim, a_sim, plag = similarity_for_pair(
            df.loc[i, "norm_tokens"],
            df.loc[j, "norm_tokens"],
            df.loc[i, "ast_nodes"],
            df.loc[j, "ast_nodes"],
        )
        results.append({
            "i": i,
            "j": j,
            "lang_i": df.loc[i, "language"],
            "lang_j": df.loc[j, "language"],
            "token_sim": t_sim,
            "ast_sim": a_sim,
            "plag_percent": plag
        })
    return pd.DataFrame(results).sort_values("plag_percent", ascending=False)

def compare_row_vs_all(df, target_row):
    if target_row not in df.index:
        raise ValueError("Invalid row index")

    results = []
    for i in df.index:
        if i == target_row:
            continue

        t_sim, a_sim, plag = similarity_for_pair(
            df.loc[target_row, "norm_tokens"],
            df.loc[i, "norm_tokens"],
            df.loc[target_row, "ast_nodes"],
            df.loc[i, "ast_nodes"],
        )
        results.append({
            "target": target_row,
            "other": i,
            "language": df.loc[i, "language"],
            "token_sim": t_sim,
            "ast_sim": a_sim,
            "plag_percent": plag
        })

    return pd.DataFrame(results).sort_values("plag_percent", ascending=False)

# =========================
# MAIN
# =========================

if __name__ == "__main__":
    print("\n=== Row 0 vs All Others ===")
    print(compare_row_vs_all(df, 0).head(85))
    compare_row_vs_all(df, 0).to_csv("row_0_comparison.csv", index=False)


