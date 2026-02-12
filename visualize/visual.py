import matplotlib.pyplot as plt

from prepare.normalize import verdict

def plot_similarity(i, j, similarity):
    plt.figure(figsize=(4, 3))
    plt.bar(["Similarity"], [similarity * 100])
    plt.ylim(0, 100)
    plt.title(f"Program {i} vs {j}")
    plt.ylabel("Similarity %")
    plt.show()



def print_report(reference_index, compared_index, ref_lang, comp_lang, ref_tokens, comp_tokens, segs, similarity):
    matched = sum(k for _, _, k in segs)
    print("\n" + "=" * 72)
    print("DETAILED PLAGIARISM ANALYSIS (RKRGST)")
    print("=" * 72)
    print(f"Reference Program Index : {reference_index}")
    print(f"Compared Program Index  : {compared_index}")
    print(f"Reference Language      : {ref_lang}")
    print(f"Compared Language       : {comp_lang}")
    print("-" * 72)
    print(f"Tokens (Reference)      : {len(ref_tokens)}")
    print(f"Tokens (Compared)       : {len(comp_tokens)}")
    print(f"Matching Tiles          : {len(segs)}")
    print(f"Matched Tokens          : {matched}")
    print(f"Similarity Score        : {similarity * 100:.2f}%")
    print(f"VERDICT                 : {verdict(similarity)}")
    print("=" * 72)