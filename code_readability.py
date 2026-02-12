import argparse
import re
import statistics
import math
from pathlib import Path


# ------------------ Utility ------------------

def entropy(values):
    if not values:
        return 0.0
    total = sum(values)
    probs = [v / total for v in values if v > 0]
    return -sum(p * math.log2(p) for p in probs)


# ------------------ Core Detection ------------------

def detect_ai_or_human(code: str, language: str):
    language = language.lower()

    lines = code.splitlines()

    # -------- Collected signals --------
    operator_styles = []
    indent_lengths = []
    blank_gaps = []

    trailing_ws = 0
    tab_indent = 0

    last_code_line = None
    current_gap = 0

    operator_pattern = re.compile(
        r"(\w)(\s*)(==|!=|<=|>=|=|\+|-|\*|/|&&|\|\|)(\s*)(\w)"
    )

    for idx, line in enumerate(lines):
        # ---------- Blank-line rhythm ----------
        if not line.strip():
            if last_code_line is not None:
                current_gap += 1
            continue

        if current_gap > 0:
            blank_gaps.append(current_gap)
            current_gap = 0

        last_code_line = idx

        # ---------- Trailing whitespace ----------
        if line.rstrip() != line:
            trailing_ws += 1

        # ---------- Indentation ----------
        indent = re.match(r"[ \t]*", line).group()
        if indent:
            indent_lengths.append(len(indent))
            if "\t" in indent:
                tab_indent += 1

        # ---------- Operator spacing style ----------
        for m in operator_pattern.finditer(line):
            left_space = len(m.group(2))
            right_space = len(m.group(4))
            operator_styles.append((left_space, right_space))

    # -------- Statistical measures --------
    operator_entropy = entropy(
        [operator_styles.count(x) for x in set(operator_styles)]
    )

    indent_variance = (
        statistics.pvariance(indent_lengths)
        if len(indent_lengths) > 1 else 0
    )

    blank_variance = (
        statistics.pvariance(blank_gaps)
        if len(blank_gaps) > 1 else 0
    )

    # -------- AI-likeness score --------
    ai_score = 0

    # Over-consistent operator formatting
    if operator_entropy < 1.2:
        ai_score += 30

    # Uniform indentation
    if indent_variance < 6:
        ai_score += 20

    # Regular blank-line rhythm
    if blank_variance < 1:
        ai_score += 15

    # No sloppy artifacts
    if trailing_ws == 0:
        ai_score += 10

    if tab_indent == 0:
        ai_score += 5

    # -------- Verdict --------
    if ai_score >= 60:
        verdict = "AI-generated"
    elif ai_score >= 35:
        verdict = "Possibly AI-generated"
    else:
        verdict = "Human-written"

    return {
        "verdict": verdict,
        "ai_score": ai_score,
        "operator_entropy": round(operator_entropy, 2),
        "indent_variance": round(indent_variance, 2),
        "blank_line_variance": round(blank_variance, 2),
        "trailing_whitespace_lines": trailing_ws,
        "tab_indentation_lines": tab_indent,
    }


# ------------------ CLI Tool ------------------

def main():
    parser = argparse.ArgumentParser(
        description="AI vs Human Code Detection Tool (probabilistic)"
    )
    parser.add_argument("file", help="Source code file")
    parser.add_argument(
        "--lang",
        required=True,
        help="Language (java, python, cpp, javascript, etc.)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output result as JSON"
    )

    args = parser.parse_args()

    code = Path(args.file).read_text(encoding="utf-8")
    result = detect_ai_or_human(code, args.lang)

    if args.json:
        import json
        print(json.dumps(result, indent=2))
    else:
        print("\n🧠 AI Code Detection Report")
        print("==========================")
        print(f"File     : {args.file}")
        print(f"Language : {args.lang}\n")

        print(f"Verdict  : {result['verdict']}")
        print(f"AI Score : {result['ai_score']}/100\n")

        print("Key signals:")
        print(f"- Operator entropy: {result['operator_entropy']}")
        print(f"- Indent variance: {result['indent_variance']}")
        print(f"- Blank-line variance: {result['blank_line_variance']}")
        print(f"- Trailing whitespace: {result['trailing_whitespace_lines']}")
        print(f"- Tab-indented lines: {result['tab_indentation_lines']}")

        print("\n⚠️ Note:")
        print("This tool provides probabilistic evidence, not absolute proof.")


if __name__ == "__main__":
    main()
