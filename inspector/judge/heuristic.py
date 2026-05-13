import re

def _parse_key_value_lines(text: str) -> dict:
    """
    解析常见的 Key: Value 输出（适配 ideviceinfo / idevicediagnostics 常见文本形式）
    """
    d = {}
    if not text:
        return d
    for line in text.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip()
        # 尝试把数字转成 int/float，失败就保持字符串
        if re.fullmatch(r"-?\d+", v):
            d[k] = int(v)
        elif re.fullmatch(r"-?\d+\.\d+", v):
            d[k] = float(v)
        else:
            d[k] = v
    return d

def parse_gasgauge(raw_text: str) -> dict:
    """
    解析 `idevicediagnostics diagnostics gasgauge` 的输出。
    目标字段（尽量获取）：CycleCount, DesignCapacity, FullChargeCapacity
    """
    d = _parse_key_value_lines(raw_text)

    # 有些环境字段名可能略有差异（尽量兼容）
    # 你可以根据实际输出再扩展别名表
    alias_map = {
        "CycleCount": ["CycleCount", "BatteryCycleCount"],
        "DesignCapacity": ["DesignCapacity", "DesignCap", "NominalChargeCapacity"],
        "FullChargeCapacity": ["FullChargeCapacity", "MaxCapacity", "AppleRawMaxCapacity"],
        "Temperature": ["Temperature", "Temp"],
        "Voltage": ["Voltage", "BatteryVoltage"],
    }

    out = {}
    for std_key, aliases in alias_map.items():
        for a in aliases:
            if a in d:
                out[std_key] = d[a]
                break
    # 也把原始解析结果附带返回，方便排障
    out["_raw_kv"] = d
    return out

def judge_battery_from_gasgauge(gas: dict, battery_domain: dict | None = None) -> dict:
    """
    电池弱判定：用 gasgauge（优先）+ battery domain（辅助）
    输出：result / risk / confidence / reasons / facts
    """
    reasons = []
    facts = {}

    cycle = gas.get("CycleCount")
    design = gas.get("DesignCapacity")
    full = gas.get("FullChargeCapacity")

    if cycle is not None:
        facts["cycle_count"] = cycle
        # 规则：循环次数很高 → 高风险
        if isinstance(cycle, (int, float)) and cycle > 1000:
            reasons.append(f"CycleCount={cycle} (>1000)")

    ratio = None
    if isinstance(design, (int, float)) and isinstance(full, (int, float)) and design > 0:
        ratio = full / design
        facts["capacity_ratio"] = round(ratio, 4)
        facts["design_capacity"] = design
        facts["full_charge_capacity"] = full
        # 规则：容量衰减严重
        if ratio < 0.80:
            reasons.append(f"CapacityRatio={ratio:.2f} (<0.80)")

    # 如果 gasgauge 缺失，用 battery domain 做兜底（仅能做低可信推断）
    if not gas or (cycle is None and ratio is None):
        if battery_domain:
            # BatteryCurrentCapacity 是“当前电量”，不是健康度，但可用于“无 gasgauge 情况下”的辅助提示[5](https://blog.csdn.net/qq_29755301/article/details/145496887)[6](https://www.cnblogs.com/hyhyhy/articles/10578065.html)
            if "BatteryCurrentCapacity" in battery_domain:
                facts["battery_current_capacity"] = battery_domain.get("BatteryCurrentCapacity")
            reasons.append("GasGaugeUnavailableOrIncomplete")
        else:
            reasons.append("NoBatteryEvidence")

    # 输出决策（PoC 阶段先用简单规则）
    if "NoBatteryEvidence" in reasons:
        return {
            "result": "unknown",
            "risk": "unknown",
            "confidence": 0.20,
            "reasons": reasons,
            "facts": facts
        }

    # 高风险：满足任一强条件
    if any(r.startswith("CycleCount=") for r in reasons) or any(r.startswith("CapacityRatio=") for r in reasons):
        return {
            "result": "suspect_replaced",
            "risk": "high",
            "confidence": 0.85,
            "reasons": reasons,
            "facts": facts
        }

    # 有 gasgauge 且未触发强条件
    if ratio is not None or cycle is not None:
        return {
            "result": "likely_original",
            "risk": "low",
            "confidence": 0.75,
            "reasons": reasons if reasons else ["NoAnomalyDetected"],
            "facts": facts
        }

    # 兜底：只有 battery domain
    return {
        "result": "need_manual_check",
        "risk": "medium",
        "confidence": 0.45,
        "reasons": reasons,
        "facts": facts
    }

def apply_official_override(official: dict | None, part_key: str, heuristic: dict) -> dict:
    """
    官方强判定覆盖弱判定：
    - unknown → 确认为非正品/未知来源（风险高）
    - genuine / used → 认为正品/原厂拆机件（风险低/中）
    - unverified → 主板异常类（风险高）
    参考 Apple 官方对标签含义说明。[3](https://www.techbloat.com/how-to-install-and-use-the-apple-devices-app-on-windows-11.html)
    """
    if not official or part_key not in official:
        return heuristic

    status = official.get(part_key)
    if status is None:
        return heuristic

    # 映射到统一输出
    if status == "unknown":
        return {
            **heuristic,
            "official_status": "unknown",
            "result": "confirmed_not_genuine_or_unverified",
            "risk": "high",
            "confidence": 0.99,
            "reasons": heuristic.get("reasons", []) + ["OfficialPartsHistory=unknown"]
        }
    if status == "unverified":
        return {
            **heuristic,
            "official_status": "unverified",
            "result": "confirmed_unverified",
            "risk": "high",
            "confidence": 0.99,
            "reasons": heuristic.get("reasons", []) + ["OfficialPartsHistory=unverified"]
        }
    if status == "genuine":
        return {
            **heuristic,
            "official_status": "genuine",
            "result": "confirmed_genuine",
            "risk": "low",
            "confidence": 0.99,
            "reasons": heuristic.get("reasons", []) + ["OfficialPartsHistory=genuine"]
        }
    if status == "used":
        return {
            **heuristic,
            "official_status": "used",
            "result": "confirmed_used_genuine_part",
            "risk": "medium",
            "confidence": 0.95,
            "reasons": heuristic.get("reasons", []) + ["OfficialPartsHistory=used"]
        }
    if status == "repair_incomplete":
        return {
            **heuristic,
            "official_status": "repair_incomplete",
            "result": "repair_calibration_incomplete",
            "risk": "medium",
            "confidence": 0.90,
            "reasons": heuristic.get("reasons", []) + ["OfficialPartsHistory=repair_incomplete"]
        }
    return heuristic

def build_summary(battery_j: dict, official: dict | None) -> dict:
    """
    生成总摘要：overall_result / risk_level / confidence
    PoC 先以电池为核心（后续你可以把 display/camera 等合并进去）
    """
    overall = battery_j.get("result", "unknown")
    risk = battery_j.get("risk", "unknown")
    conf = float(battery_j.get("confidence", 0.2))

    return {
        "overall_result": overall,
        "risk_level": risk,
        "confidence": round(conf, 2),
        "official_present": bool(official)
    }

def heuristic_judge(report: dict) -> dict:
    """
    report 输入来自 runner（包含 battery / diagnostics / official_check 等）
    """
    battery_domain = report.get("battery") or {}
    diagnostics = report.get("diagnostics") or {}
    official = report.get("official_check")

    gas_raw = diagnostics.get("gasgauge")  # 这是你在 diagnostics.py 里存的 raw 文本
    gas = parse_gasgauge(gas_raw) if isinstance(gas_raw, str) else {}

    battery_h = judge_battery_from_gasgauge(gas, battery_domain)
    battery_final = apply_official_override(official, "battery", battery_h)

    return {
        "summary": build_summary(battery_final, official),
        "battery": battery_final,
        "facts": {
            "gasgauge": gas,
        }
    }
``