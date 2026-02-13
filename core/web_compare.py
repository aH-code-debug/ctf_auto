# core/web_compare.py

import requests
import time
from urllib.parse import urlencode, urlparse, parse_qs, urlunparse

COMMON_IDS = [1, 2, 3, 10, 100]
METHODS = ["GET", "POST"]

def fetch(url, method="GET", headers=None, data=None):
    headers = headers or {}
    start = time.time()
    try:
        if method == "POST":
            r = requests.post(url, headers=headers, data=data, timeout=6)
        else:
            r = requests.get(url, headers=headers, timeout=6)
        elapsed = time.time() - start
        return {
            "status": r.status_code,
            "len": len(r.content),
            "headers": dict(r.headers),
            "time": round(elapsed, 3),
            "text": r.text[:500]  # preview only
        }
    except Exception:
        return None

def with_query(url, **params):
    p = urlparse(url)
    q = parse_qs(p.query)
    for k, v in params.items():
        q[k] = [str(v)]
    new_q = urlencode(q, doseq=True)
    return urlunparse((p.scheme, p.netloc, p.path, p.params, new_q, p.fragment))

def compare_responses(a, b):
    diffs = {}
    if not a or not b:
        return diffs
    if a["status"] != b["status"]:
        diffs["status"] = (a["status"], b["status"])
    size_delta = abs(a["len"] - b["len"])
    if size_delta > 512:
        diffs["size_delta"] = size_delta
    if a["time"] and b["time"] and abs(a["time"] - b["time"]) > 0.4:
        diffs["timing_delta"] = abs(a["time"] - b["time"])
    # header drift (presence/absence)
    hdr_keys = set(a["headers"].keys()) ^ set(b["headers"].keys())
    if hdr_keys:
        diffs["header_drift"] = list(hdr_keys)[:5]
    return diffs

def run_web_api_comparison(base_url):
    findings = []

    # Baseline
    base = fetch(base_url)
    if not base:
        return findings

    # ID-based comparisons
    for i in COMMON_IDS:
        test_url = with_query(base_url, id=i)
        r = fetch(test_url)
        diffs = compare_responses(base, r)
        if diffs:
            findings.append({
                "type": "ID-based response variance",
                "confidence": 0.7,
                "details": diffs,
                "target": test_url
            })

    # Method comparisons
    for m in METHODS:
        r = fetch(base_url, method=m)
        diffs = compare_responses(base, r)
        if diffs:
            findings.append({
                "type": "HTTP method variance",
                "confidence": 0.65,
                "details": diffs,
                "target": f"{base_url} [{m}]"
            })

    # Auth header toggle (no brute force)
    auth_headers = {"Authorization": "Bearer test"}
    r_auth = fetch(base_url, headers=auth_headers)
    diffs = compare_responses(base, r_auth)
    if diffs:
        findings.append({
            "type": "Auth header influence",
            "confidence": 0.75,
            "details": diffs,
            "target": base_url
        })

    return findings
