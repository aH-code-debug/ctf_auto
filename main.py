from core.extractor import extract_data
from core.heuristics import run_heuristics
from core.decode_graph import decode_graph_all
from core.checklist import get_checklist
from core.flag_detector import detect_flags
from core.web_compare import run_web_api_comparison

def main():
    print("\n=== Upgraded CTF Automation Tool ===")
    print("1) URL (Web Analysis)")
    print("2) File (Binary/Text Analysis)")
    print("3) Text (Direct Analysis)")

    choice = input("\nEnter choice: ").strip()
    input_type = {"1": "url", "2": "file", "3": "text"}.get(choice)

    if not input_type:
        print("[-] Invalid input type.")
        return

    user_input = input(f"\nEnter {input_type.upper()}: ").strip()
    extracted = extract_data(input_type, user_input)

    if not extracted:
        print("[-] No data extracted.")
        return

    # --- Phase 1: Web Comparison (If URL) ---
    if input_type == "url":
        print("\n[+] Running Web API Comparison...")
        web_findings = run_web_api_comparison(user_input)
        for find in web_findings:
            print(f"  [!] {find['type']} at {find['target']} (Confidence: {find['confidence']})")

    # --- Phase 2: Heuristics ---
    print("\n[+] Running Heuristic Analysis...")
    heuristics = run_heuristics(extracted)
    for h in heuristics:
        print(f"  - {h[0]} (Value/Entropy: {h[1]})")

    # --- Phase 3: Multi-Layer Decoding ---
    print("\n[+] Running Automated Decode Pipeline (Base64/Gzip/Zlib/ROT13)...")
    results = decode_graph_all(extracted)
    
    # Collect all text variants for flag detection
    all_text_variants = [extracted]
    if results:
        print("\n=== Decoded Candidates ===")
        for res in results:
            print(f"  - Method: {res['method']}")
            print(f"    Preview: {res['preview']}")
            if isinstance(res['data'], str):
                all_text_variants.append(res['data'])

    # --- Phase 4: Flag Detection ---
    print("\n[+] Searching for Flags...")
    flags = detect_flags(all_text_variants)
    if flags:
        print("\n=== Potential Flags Found! ===")
        for f in flags:
            print(f"  [!] {f['flag']} (Confidence: {f['confidence']})")
            print(f"      Signals: {', '.join(f['signals'])}")
    else:
        print("  No flags detected.")

    # --- Phase 5: Manual Checklist ---
    print("\n=== Suggested Manual Checks ===")
    domain = "web" if input_type == "url" else "general"
    for step in get_checklist(domain):
        print(f"[ ] {step}")

if __name__ == "__main__":
    main()
