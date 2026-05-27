import logging

from app.core.models import TransformWarning

logger = logging.getLogger(__name__)


def round_2(value: float | int | None) -> float | None:
    """保留两位小数。None 不变，不把空值变成 0。"""
    if value is None:
        return None
    return round(float(value), 2)


def calc_total_count(component_count: int, quantity: int) -> int:
    """计算总数 = 构件数 × 数量。"""
    return component_count * quantity


def calc_total_length(total_count: int, length: float | None) -> float | None:
    """计算总长 = 总数 × 长度(mm)。保留两位小数。"""
    if length is None:
        return None
    return round_2(total_count * length)


def calc_cut_length(
    length: float | int | None,
    left_in: float | int | None = None,
    right_in: float | int | None = None,
) -> float | None:
    """计算下料长度 = 长度(mm) - 左进 - 右进。

    左进/右进为空时按 0 计算，保留两位小数。
    """
    if length is None:
        return None
    left = 0 if left_in is None else float(left_in)
    right = 0 if right_in is None else float(right_in)
    return round(float(length) - left - right, 2)


def calc_plate_unit_weight(spec: float, width: float, cut_length: float) -> float:
    """计算钢板理论单重（未四舍五入的原始值）。

    理单重 = 规格 × 宽度 × 下料长度 × 7.85 / 1000000
    注意：返回原始值，由调用方分别 round 理单重和理总重。
    """
    return spec * width * cut_length * 7.85 / 1_000_000


def calc_plate_total_weight(unit_weight: float | None, total_count: int) -> float | None:
    """计算钢板理论总重 = 理单重 × 总数，保留两位小数。"""
    if unit_weight is None:
        return None
    return round_2(unit_weight * total_count)


def calc_table_total_weight(total_weight: float | None, component_count: int) -> float | None:
    """计算表总重 = 总重 × 构件数。"""
    if total_weight is None:
        return None
    return round_2(total_weight * component_count)


def calc_d8_unit_weight(cut_length: float) -> float:
    """计算 D8 理单重（未四舍五入的原始值）。

    理单重 = 0.395 × 下料长度 / 1000
    注意：返回原始值，由调用方分别 round 理单重和理总重。
    """
    return 0.395 * cut_length / 1000


def calc_d8_total_weight(unit_weight: float | None, total_count: int) -> float | None:
    """计算 D8 理总重 = 理单重 × 总数，保留两位小数。"""
    if unit_weight is None:
        return None
    return round_2(unit_weight * total_count)
