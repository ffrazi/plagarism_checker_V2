def rkrgst_segments(t1, t2, min_len=3):
    used1 = [False] * len(t1)
    used2 = [False] * len(t2)
    segments = []

    while True:
        best_len = 0
        best_pos = None

        for i in range(len(t1)):
            if used1[i]:
                continue
            for j in range(len(t2)):
                if used2[j]:
                    continue

                k = 0
                while (
                    i + k < len(t1)
                    and j + k < len(t2)
                    and not used1[i + k]
                    and not used2[j + k]
                    and t1[i + k] == t2[j + k]
                ):
                    k += 1

                if k > best_len:
                    best_len = k
                    best_pos = (i, j, k)

        if best_len < min_len:
            break

        i, j, k = best_pos
        for x in range(k):
            used1[i + x] = True
            used2[j + x] = True

        segments.append((i, j, k))

    return segments
