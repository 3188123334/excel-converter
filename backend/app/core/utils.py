import logging
import uuid
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


def clean_text(value: object) -> str:
    """清洗文本，去除首尾空白，None 转空字符串。"""
    if value is None:
        return ""
    text = str(value).strip()
    return text


def safe_int(value: object, default: int = 0) -> int:
    """安全转换为整数。"""
    if value is None:
        return default
    try:
        if isinstance(value, (int, float)):
            return int(value)
        text = str(value).strip()
        if text == "":
            return default
        return int(float(text))
    except (ValueError, TypeError):
        logger.warning("safe_int 转换失败: %s, 使用默认值 %s", value, default)
        return default


def safe_float(value: object, default: float = 0.0) -> float:
    """安全转换为浮点数。"""
    if value is None:
        return default
    try:
        if isinstance(value, (int, float)):
            return float(value)
        text = str(value).strip()
        if text == "":
            return default
        return float(text)
    except (ValueError, TypeError):
        logger.warning("safe_float 转换失败: %s, 使用默认值 %s", value, default)
        return default


def is_blank(value: object) -> bool:
    """判断值是否为空。严格区分空值和 0。"""
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def ensure_dir(path: Path) -> None:
    """确保目录存在。"""
    path.mkdir(parents=True, exist_ok=True)


def make_safe_filename(original_name: str) -> str:
    """生成安全的输出文件名，避免冲突。"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    short_id = uuid.uuid4().hex[:6]
    return f"处理后_{timestamp}_{short_id}.xlsx"
