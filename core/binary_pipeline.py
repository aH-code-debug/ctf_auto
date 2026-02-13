# core/binary_pipeline.py
import base64
import gzip
import zlib

def fix_base64_padding(s: str) -> str:
    s = s.strip()
    missing = len(s) % 4
    if missing:
        s += "=" * (4 - missing)
    return s

def auto_binary_pipeline(text):
    results = []

    if not isinstance(text, str):
        return results

    cleaned = fix_base64_padding(text)

    # Step 1: Base64 decode
    try:
        raw = base64.b64decode(cleaned)
        results.append({
            "step": "base64_decode",
            "type": "bytes",
            "data": raw
        })
    except Exception:
        return results

    # 🔑 Step 2: RAW DEFLATE (must be first)
    try:
        out = zlib.decompress(raw, -15)
        results.append({
            "step": "raw_deflate_decompress",
            "type": "bytes",
            "data": out
        })
        raw = out
    except Exception:
        pass

    # Step 3: gzip
    if raw.startswith(b"\x1f\x8b"):
        try:
            raw = gzip.decompress(raw)
            results.append({
                "step": "gzip_decompress",
                "type": "bytes",
                "data": raw
            })
        except Exception:
            pass

    # Step 4: zlib (with header)
    try:
        raw = zlib.decompress(raw)
        results.append({
            "step": "zlib_decompress",
            "type": "bytes",
            "data": raw
        })
    except Exception:
        pass

    return results

