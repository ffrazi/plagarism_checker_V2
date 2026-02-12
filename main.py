from reconstruct_prg import reconstruct_programs
from prepare.normalize import normalize_legible, verdict
from algo.rkr_gst import rkrgst_segments
from prepare.load import load_and_prepare
from visualize.visual import plot_similarity, print_report
from pair import analyze_pair


CSV_FILE = "climbing_stairs.csv"

def main():
    programs, languages, tokenized_programs = load_and_prepare(CSV_FILE)

    # =====================================================
    # REFERENCE-BASED PLAGIARISM ANALYSIS (IMPORTANT)
    # =====================================================
    REFERENCE_INDEX = 3

    ref_tokens = tokenized_programs[REFERENCE_INDEX]
    ref_lang = languages[REFERENCE_INDEX]

    print(f"\n[+] Using Program {REFERENCE_INDEX} as REFERENCE")
    print(f"[+] Reference Language: {ref_lang}\n")

    for i in range(len(tokenized_programs)):
        if i == REFERENCE_INDEX:
            continue

        t2 = tokenized_programs[i]
        segs, similarity = analyze_pair(ref_tokens, t2)

        if not segs:
            print(f"[i] Compared {REFERENCE_INDEX} vs {i} → No matching segments")
            continue

        print_report(REFERENCE_INDEX, i, ref_lang, languages[i], ref_tokens, t2, segs, similarity)

if __name__ == "__main__":
    main()
