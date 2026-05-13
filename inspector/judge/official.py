import json
from pathlib import Path

# Apple “部件与维修历史”常见标签映射（你也可以按业务扩展）
# 参考 Apple 官方文档中的“正品/未知/二手/未验证”等含义。[3](https://www.techbloat.com/how-to-install-and-use-the-apple-devices-app-on-windows-11.html)
_ALLOWED = {
    "genuine",         # 正品
    "unknown",         # 未知
    "used",            # 二手
    "unverified",      # 未验证
    "repair_incomplete",  # 完成维修/需校准（可选）
    None
}

def load_official_json(path: str | None):
    """
    读取用户手工提供的官方判定结果（部件与维修历史）
    JSON 示例：
    {
      "battery": "unknown",
      "display": "genuine",
      "rear_camera": "genuine",
      "front_camera": "genuine",
      "logic_board": null
    }
    """
    if not path:
        return None
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"official json not found: {path}")
    obj = json.loads(p.read_text(encoding="utf-8"))

    # 简单校验
    cleaned = {}
    for k, v in obj.items():
        if v not in _ALLOWED:
            raise ValueError(f"official.{k} has invalid value: {v}")
        cleaned[k] = v
    return cleaned