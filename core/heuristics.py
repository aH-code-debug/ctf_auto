import math
import string

def entropy(s):
    if not s:
        return 0
    probs = [s.count(c) / len(s) for c in set(s)]
    return -sum(p * math.log2(p) for p in probs)

def run_heuristics(text):
    signals = []

    e = entropy(text)
    if e > 4.0:
        signals.append(("High-entropy string", round(e, 2)))

    if all(c in string.printable for c in text):
        signals.append(("Mostly printable", None))

    return signals
