def extract_data(input_type, value):
    if input_type == "text":
        return value.strip()

    if input_type == "file":
        try:
            with open(value, "r", errors="ignore") as f:
                return f.read()
        except Exception:
            return ""

    if input_type == "url":
        return value.strip()

    return ""
