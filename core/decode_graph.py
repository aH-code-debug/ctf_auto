# core/decode_graph.py
from core.binary_pipeline import auto_binary_pipeline
from core.text_decoder import decode_text_layers

def decode_graph_all(text):
    candidates = []
    
    # Try Binary Pipeline (B64 -> Decompress)
    bin_results = auto_binary_pipeline(text)
    for res in bin_results:
        try:
            # Try to convert bytes to printable string for preview
            decoded_str = res['data'].decode('utf-8', errors='ignore')
            candidates.append({
                "method": res['step'],
                "preview": decoded_str[:60].replace('\n', ' '),
                "data": decoded_str
            })
        except:
            candidates.append({
                "method": res['step'],
                "preview": f"<Binary Data: {len(res['data'])} bytes>",
                "data": res['data']
            })

    # Try Text Layers (ROT13, etc)
    text_results = decode_text_layers(text)
    for method, val in text_results:
        candidates.append({
            "method": method,
            "preview": val[:60].replace('\n', ' '),
            "data": val
        })

    return candidates
