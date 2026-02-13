import re
import math
import string

FLAG_REGEX = r'\b[a-zA-Z0-9_]+\{[^}]{4,100}\}'

def entropy(s):
    probs = [s.count(c) / len(s) for c in set(s)]
    return -sum(p * math.log2(p) for p in probs)

def score_flag(s):
    score = 0
    signals = []

    if re.search(FLAG_REGEX, s):
        score += 0.5; signals.append("flag_pattern")

    if 15 <= len(s) <= 60:
        score += 0.2; signals.append("length")

    if 3.0 <= entropy(s) <= 5.5:
        score += 0.2; signals.append("entropy")

    if all(c in string.printable for c in s):
        score += 0.1; signals.append("printable")

    return round(min(score, 1.0), 2), signals

def detect_flags(texts):
    found = []

    for t in texts:
        for match in re.findall(FLAG_REGEX, t):
            score, signals = score_flag(match)
            found.append({
                "flag": match,
                "confidence": score,
                "signals": signals
            })

    return sorted(found, key=lambda x: x["confidence"], reverse=True)
