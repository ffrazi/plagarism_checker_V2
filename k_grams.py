import pandas as pd
import re
import hashlib
import redis
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# =====================================================
# 1. LOAD DATASET  ✅ YOUR DATASET
# =====================================================


df = pd.read_csv("./trapping_rain_water.csv")

# =====================================================
# 2. EXCEL ROW OF REFERENCE PROGRAM
# =====================================================
REFERENCE_EXCEL_ROW =   49  # first program is on Excel row 2
REFERENCE_DF_INDEX = REFERENCE_EXCEL_ROW - 2

reference_code = df.loc[REFERENCE_DF_INDEX, "code"]

# =====================================================
# 3. CONFIGURATION
# =====================================================
K = 5
WINDOW = 4



# =====================================================
# 4. NORMALIZATION (CROSS-LANGUAGE)
# =====================================================


def normalize(code):
    KEYWORDS = {
    'if', 'else', 'for', 'while', 'return',
    'class', 'def', 'public', 'static',
    'void', 'int', 'new', 'self', 'this'
    }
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

# =====================================================
# 5. K-GRAM + WINNOWING
# =====================================================
def get_fingerprints(code):
    tokens = normalize(code)

    if len(tokens) < K:
        return set()

    kgrams = [
        " ".join(tokens[i:i + K])
        for i in range(len(tokens) - K + 1)
    ]

    hashes = [
        int(hashlib.sha1(kg.encode()).hexdigest(), 16)
        for kg in kgrams
    ]

    if len(hashes) < WINDOW:
        fingerprints = set(hashes)
    else:
        fingerprints = set()
        for i in range(len(hashes) - WINDOW + 1):
            fingerprints.add(min(hashes[i:i + WINDOW]))

#=====================================================
#FINAL HASHING
#=====================================================

    final_fingerprints=set(
        hashlib.md5(str(h).encode()).hexdigest() 
        for h in fingerprints
    )

    return final_fingerprints
# =====================================================
# 6. REDIS HELPERS
# =====================================================

def store_fingerprints(doc_id, fingerprints):
    if not fingerprints:
        return
    key = f"doc:{doc_id}"
    r.delete(key)                 # overwrite if exists
    r.sadd(key, *fingerprints)    # Redis SET

def get_redis_fingerprints(doc_id):
    key = f"doc:{doc_id}"
    return r.smembers(key)


reference_fp = get_fingerprints(reference_code)

# =====================================================
# 6. REFERENCE vs ALL (EXCEL ROW NUMBERS)
# =====================================================
results = []

store_fingerprints(REFERENCE_EXCEL_ROW, reference_fp)
for df_index in range(len(df)):
    excel_row = df_index + 2   # REAL Excel row number

    target_code = df.loc[df_index, "code"]
    target_fp = get_fingerprints(target_code)
    store_fingerprints(excel_row, target_fp)


    if not reference_fp or not target_fp:
        score = 0.0
    else:
        common = len(reference_fp & target_fp)
        denom = min(len(reference_fp), len(target_fp))
        score = (common / denom) * 100 if denom > 0 else 0.0

    if score >= 70:
        verdict = "HIGH PLAGIARISM"
    elif score >= 40:
        verdict = "MODERATE PLAGIARISM"
    else:
        verdict = "LOW PLAGIARISM"

    results.append({
        "Reference_Program_Excel_Row": REFERENCE_EXCEL_ROW,
        "Compared_With_Program_Excel_Row": excel_row,
        "Compared_Language": df.loc[df_index, "language"],
        "Plagiarism_Score_%": round(score, 2),
        "Final_Verdict": verdict
    })

# =====================================================
# 7. SAVE OUTPUT
# =====================================================
results_df = pd.DataFrame(results)

results_df.to_csv(
    "./trapping_rain_waterKgRESULTS1.csv",
    index=False
)

print("✅ K-gram + Winnowing plagiarism analysis COMPLETE")
print(results_df.head())