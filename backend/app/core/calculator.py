import logging

from app.core.models import SECTION_WEIGHT_TABLE, RawRow, TransformWarning

logger = logging.getLogger(__name__)


def calc_total_count(component_count: int, quantity: int) -> int:
    """计算总数 = 构件数 × 数量。"""
    return component_count * quantity


def calc_total_length(total_count: int, length: float) -> float:
    """计算总长 = 总数 × 长度(mm)。"""
    return total_count * length


def calc_plate_theory_single_weight(spec: float, width: float, length: float) -> float:
    """计算钢板理论单重。

    理单重 = 规格 × 宽度 × 长度(mm) × 7.85 / 1000000
    """
    return spec * width * length * 7.85 / 1_000_000


def calc_plate_theory_total_weight(theory_single_weight: float, total_count: int) -> float:
    """计算钢板理论总重 = 理单重 × 总数。"""
    return theory_single_weight * total_count


def calc_s_type_theory_weights(
    spec: str, length: float, total_count: int, row_number: int
) -> tuple[float | None, float, list[TransformWarning]]:
    """计算 s 类现场散件的理论重量。

    返回：(比重, 理单重, 理总重, warnings)
    """
    warnings: list[TransformWarning] = []

    density = SECTION_WEIGHT_TABLE.get(spec)
    if density is None:
        warnings.append(
            TransformWarning(
                row_number=row_number,
                message=f"s 类规格 {spec} 未找到比重，理单重取原始单毛重",
            )
        )
        return None, 0.0, 0.0, warnings

    # 理单重 = 比重 × 长度(mm) / 1000
    theory_single_weight = density * length / 1000
    theory_total_weight = theory_single_weight * total_count
    return density, theory_single_weight, theory_total_weight, warnings


def calc_table_net_weight(total_net_weight: float, component_count: int) -> float:
    """计算表净重 = 总净重 × 构件数。"""
    return total_net_weight * component_count


def calc_table_gross_weight(total_gross_weight: float, component_count: int) -> float:
    """计算表毛重 = 总毛重 × 构件数。"""
    return total_gross_weight * component_count
