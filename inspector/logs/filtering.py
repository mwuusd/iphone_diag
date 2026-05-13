from pathlib import Path
import re


FILTER_RULES = {
    "battery": ["battery", "power", "PowerLog", "thermal"],
    "screen": ["display", "backlight", "graphics", "HID"],
    "camera": ["camera", "isp", "avfoundation", "truedepth"],
}


def line_matches_subsystem_keywords(line: str, keywords: list[str]) -> bool:
    line_lower = line.lower()
    if "subsystem" not in line_lower:
        return False

    match = re.search(r"subsystem\s*[=:]\s*([^\s,;]+)", line, flags=re.IGNORECASE)
    if not match:
        return False

    subsystem_value = match.group(1).lower()
    for keyword in keywords:
        key_lower = keyword.lower()
        if len(key_lower) <= 3:
            if re.search(
                rf"(?<![a-z0-9]){re.escape(key_lower)}(?![a-z0-9])",
                subsystem_value,
            ):
                return True
        elif key_lower in subsystem_value:
            return True

    return False


def filter_lines_by_keywords(lines: list[str], keywords: list[str]) -> list[str]:
    return [line for line in lines if line_matches_subsystem_keywords(line, keywords)]


def filter_log_file_by_rules(source_path: str, output_dir: str) -> dict:
    source = Path(source_path)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with source.open("r", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()

    results = {}
    for category, keywords in FILTER_RULES.items():
        matched_lines = filter_lines_by_keywords(lines, keywords)
        out_path = out_dir / f"{category}.log"
        with out_path.open("w", encoding="utf-8") as f:
            if matched_lines:
                f.write("\n".join(matched_lines) + "\n")
            else:
                f.write("")

        results[category] = {
            "keywords": keywords,
            "matches": len(matched_lines),
            "output_path": str(out_path),
        }

    return {
        "source_path": str(source),
        "categories": results,
    }
