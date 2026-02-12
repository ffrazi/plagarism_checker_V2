from algo.rkr_gst import rkrgst_segments

def analyze_pair(ref_tokens, t2):
    segs = rkrgst_segments(ref_tokens, t2)
    if not segs:
        return None, 0.0
    matched = sum(k for _, _, k in segs)
    similarity = (2 * matched) / (len(ref_tokens) + len(t2))
    return segs, similarity