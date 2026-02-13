import base64
import codecs

def safe_base64(s):
    try:
        pad = len(s) % 4
        if pad:
            s += "=" * (4 - pad)
        return base64.b64decode(s).decode(errors="ignore")
    except Exception:
        return None

def rot13(s):
    try:
        return codecs.decode(s, "rot_13")
    except Exception:
        return None

def decode_text_layers(text):
    results = []

    b64 = safe_base64(text)
    if b64:
        results.append(("base64", b64))

    r13 = rot13(text)
    if r13 and r13 != text:
        results.append(("rot13", r13))

    return results
