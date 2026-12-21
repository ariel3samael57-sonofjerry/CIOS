def fmt_recon(data):
    if not isinstance(data, dict):
        return "ERROR: input must be dict"
    lines = []
    for key in sorted(data.keys()):
        val = data[key]
        if isinstance(val, (int, float)):
            lines.append(f"{key}: {val}")
        elif isinstance(val, str):
            lines.append(f"{key}: {val}")
        else:
            lines.append(f"{key}: {type(val).__name__}")
    return "\n".join(lines)

if __name__ == "__main__":
    print(fmt_recon({"status": "ok", "count": 1}))
