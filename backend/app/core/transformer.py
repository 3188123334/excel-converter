import logging

from app.core.calculator import (
    calc_plate_theory_single_weight,
    calc_plate_theory_total_weight,
    calc_s_type_theory_weights,
    calc_table_gross_weight,
    calc_table_net_weight,
    calc_total_count,
    calc_total_length,
)
from app.core.models import OutputRow, ParsedBHSpec, ParsedBOXSpec, ParsedPLSpec, RawRow, TransformResult, TransformWarning
from app.core.parser import is_profile_or_finished, is_s_type_part, parse_bh_spec, parse_box_spec, parse_pl_spec
from app.core.utils import is_blank

logger = logging.getLogger(__name__)


def transform_rows(raw_rows: list[RawRow]) -> TransformResult:
    """转换主逻辑：将原始行列表转换为输出行列表。"""
    result = TransformResult()

    # 当前构件编号和构件数，由构件主行更新
    current_component_id = ""
    current_component_count = 0

    for raw in raw_rows:
        # 判断行类型
        row_type = _classify_row(raw)

        if row_type == "component_main":
            # 构件主行：记录构件编号和构件数，不输出
            current_component_id = raw.component_id
            current_component_count = raw.quantity
            continue

        if row_type == "subtotal":
            # 构件小计行：跳过
            continue

        if row_type == "total":
            # 合计行：跳过
            continue

        if row_type == "empty":
            # 空行：跳过
            continue

        # 零件明细行：处理并输出
        spec = raw.spec

        # BH 拆分
        bh = parse_bh_spec(spec)
        if bh:
            _handle_bh(raw, bh, current_component_id, current_component_count, result)
            continue

        # BOX 拆分
        box = parse_box_spec(spec)
        if box:
            _handle_box(raw, box, current_component_id, current_component_count, result)
            continue

        # 普通零件
        _handle_normal(raw, current_component_id, current_component_count, result)

    logger.info("转换完成，输出 %d 行", len(result.output_rows))
    return result


def _classify_row(raw: RawRow) -> str:
    """判断行类型。"""
    # 构件小计行
    if "构件小计" in raw.batch or "构件小计" in raw.component_id or "构件小计" in raw.part_id or "构件小计" in raw.spec:
        return "subtotal"

    # 合计行
    if "合计" in raw.batch or "合计" in raw.component_id or "合计" in raw.part_id or "合计" in raw.spec:
        return "total"

    # 构件主行：批次有值、构件编号有值、零件号为空、规格有值、数量有值
    if not is_blank(raw.batch) and not is_blank(raw.component_id) and is_blank(raw.part_id) and not is_blank(raw.spec) and raw.quantity > 0:
        return "component_main"

    # 零件明细行
    if not is_blank(raw.part_id) and not is_blank(raw.spec) and raw.length > 0 and raw.quantity > 0:
        return "detail"

    return "empty"


def _handle_normal(
    raw: RawRow,
    component_id: str,
    component_count: int,
    result: TransformResult,
) -> None:
    """处理普通零件：1 行输入 -> 1 行输出。"""
    sequence = raw.row_number - 6
    total_count = calc_total_count(component_count, raw.quantity)
    total_length = calc_total_length(total_count, raw.length)

    # 判断零件类型，计算理论重量
    spec_value = raw.spec
    width_value = 0.0
    density_value = 0.0
    theory_single = 0.0
    theory_total = 0.0

    pl = parse_pl_spec(raw.spec)
    if pl:
        # PL 板件
        spec_value = pl.thickness
        width_value = pl.width
        theory_single = calc_plate_theory_single_weight(pl.thickness, pl.width, raw.length)
        theory_total = calc_plate_theory_total_weight(theory_single, total_count)
    elif is_s_type_part(raw.part_id):
        # s 类现场散件
        # 规格去掉 PL 前缀
        s_spec = raw.spec
        if s_spec.upper().startswith("PL"):
            s_spec = s_spec[2:]
        spec_value = s_spec
        width_value = 0.0
        density, ts, tt, warns = calc_s_type_theory_weights(s_spec, raw.length, total_count, raw.row_number)
        result.warnings.extend(warns)
        density_value = density if density is not None else 0.0
        if density is None:
            # 查不到比重，理单重取原始单毛重
            theory_single = raw.single_gross_weight
            theory_total = theory_single * total_count
        else:
            theory_single = ts
            theory_total = tt
    elif is_profile_or_finished(raw.spec):
        # 型材/成品件
        spec_value = raw.spec
        width_value = 0.0
        theory_single = raw.single_gross_weight
        theory_total = theory_single * total_count
    else:
        # 其他普通零件（非 PL、非 BH/BOX、非型材）
        # 尝试按钢板公式计算
        theory_single = calc_plate_theory_single_weight(safe_float_val(spec_value), width_value, raw.length)
        theory_total = calc_plate_theory_total_weight(theory_single, total_count)

    # 净重毛重
    table_net = calc_table_net_weight(raw.total_net_weight, component_count)
    table_gross = calc_table_gross_weight(raw.total_gross_weight, component_count)

    output = OutputRow(
        sequence=sequence,
        component_id=component_id,
        component_count=component_count,
        import_component_id="",
        row_type="",
        part_id=raw.part_id,
        import_part_id=raw.part_id,
        section=raw.spec,
        spec=spec_value,
        width=width_value,
        length=raw.length,
        left_in="",
        right_in="",
        cut_length=raw.length,
        material=raw.material,
        quantity=raw.quantity,
        total_count=total_count,
        total_length=total_length,
        density=density_value,
        theory_single_weight=theory_single,
        theory_total_weight=theory_total,
        single_net_weight=raw.single_net_weight,
        total_net_weight=raw.total_net_weight,
        table_net_weight=table_net,
        single_gross_weight=raw.single_gross_weight,
        total_gross_weight=raw.total_gross_weight,
        table_gross_weight=table_gross,
        single_area=raw.single_area,
        total_area=raw.total_area,
    )
    result.output_rows.append(output)


def _handle_bh(
    raw: RawRow,
    bh: ParsedBHSpec,
    component_id: str,
    component_count: int,
    result: TransformResult,
) -> None:
    """处理 BH 拆分：1 行输入 -> 2 行输出（BH腹 + BH盖）。"""
    sequence = raw.row_number - 6

    # === BH腹 ===
    web_quantity = raw.quantity
    web_total_count = calc_total_count(component_count, web_quantity)
    web_total_length = calc_total_length(web_total_count, raw.length)
    web_spec = bh.web_thickness
    web_width = bh.height - 2 * bh.flange_thickness
    web_theory_single = calc_plate_theory_single_weight(web_spec, web_width, raw.length)
    web_theory_total = calc_plate_theory_total_weight(web_theory_single, web_total_count)
    web_table_net = calc_table_net_weight(raw.total_net_weight, component_count)
    web_table_gross = calc_table_gross_weight(raw.total_gross_weight, component_count)

    web_row = OutputRow(
        sequence=sequence,
        component_id=component_id,
        component_count=component_count,
        import_component_id=component_id,
        row_type="BH腹",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BH腹",
        section=raw.spec,
        spec=web_spec,
        width=web_width,
        length=raw.length,
        left_in="",
        right_in="",
        cut_length=raw.length,
        material=raw.material,
        quantity=web_quantity,
        total_count=web_total_count,
        total_length=web_total_length,
        density=0.0,
        theory_single_weight=web_theory_single,
        theory_total_weight=web_theory_total,
        single_net_weight=raw.single_net_weight,
        total_net_weight=raw.total_net_weight,
        table_net_weight=web_table_net,
        single_gross_weight=raw.single_gross_weight,
        total_gross_weight=raw.total_gross_weight,
        table_gross_weight=web_table_gross,
        single_area=raw.single_area,
        total_area=raw.total_area,
    )
    result.output_rows.append(web_row)

    # === BH盖 ===
    cover_quantity = raw.quantity * 2
    cover_total_count = calc_total_count(component_count, cover_quantity)
    cover_total_length = calc_total_length(cover_total_count, raw.length)
    cover_spec = bh.flange_thickness
    cover_width = bh.flange_width
    cover_theory_single = calc_plate_theory_single_weight(cover_spec, cover_width, raw.length)
    cover_theory_total = calc_plate_theory_total_weight(cover_theory_single, cover_total_count)

    cover_row = OutputRow(
        sequence=sequence,
        component_id=component_id,
        component_count=component_count,
        import_component_id=component_id,
        row_type="BH盖",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BH盖",
        section=raw.spec,
        spec=cover_spec,
        width=cover_width,
        length=raw.length,
        left_in="",
        right_in="",
        cut_length=raw.length,
        material=raw.material,
        quantity=cover_quantity,
        total_count=cover_total_count,
        total_length=cover_total_length,
        density=0.0,
        theory_single_weight=cover_theory_single,
        theory_total_weight=cover_theory_total,
        single_net_weight=0.0,
        total_net_weight=0.0,
        table_net_weight=0.0,
        single_gross_weight=0.0,
        total_gross_weight=0.0,
        table_gross_weight=0.0,
        single_area=0.0,
        total_area=0.0,
    )
    result.output_rows.append(cover_row)


def _handle_box(
    raw: RawRow,
    box: ParsedBOXSpec,
    component_id: str,
    component_count: int,
    result: TransformResult,
) -> None:
    """处理 BOX 拆分：1 行输入 -> 2 行输出（BOX腹 + BOX盖）。"""
    sequence = raw.row_number - 6

    # === BOX腹 ===
    web_quantity = raw.quantity * 2
    web_total_count = calc_total_count(component_count, web_quantity)
    web_total_length = calc_total_length(web_total_count, raw.length)
    web_spec = box.web_thickness
    web_width = box.height - 2 * box.cover_thickness
    web_theory_single = calc_plate_theory_single_weight(web_spec, web_width, raw.length)
    web_theory_total = calc_plate_theory_total_weight(web_theory_single, web_total_count)
    web_table_net = calc_table_net_weight(raw.total_net_weight, component_count)
    web_table_gross = calc_table_gross_weight(raw.total_gross_weight, component_count)

    web_row = OutputRow(
        sequence=sequence,
        component_id=component_id,
        component_count=component_count,
        import_component_id=component_id,
        row_type="BOX腹",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BOX腹",
        section=raw.spec,
        spec=web_spec,
        width=web_width,
        length=raw.length,
        left_in="",
        right_in="",
        cut_length=raw.length,
        material=raw.material,
        quantity=web_quantity,
        total_count=web_total_count,
        total_length=web_total_length,
        density=0.0,
        theory_single_weight=web_theory_single,
        theory_total_weight=web_theory_total,
        single_net_weight=raw.single_net_weight,
        total_net_weight=raw.total_net_weight,
        table_net_weight=web_table_net,
        single_gross_weight=raw.single_gross_weight,
        total_gross_weight=raw.total_gross_weight,
        table_gross_weight=web_table_gross,
        single_area=raw.single_area,
        total_area=raw.total_area,
    )
    result.output_rows.append(web_row)

    # === BOX盖 ===
    cover_quantity = raw.quantity * 2
    cover_total_count = calc_total_count(component_count, cover_quantity)
    cover_total_length = calc_total_length(cover_total_count, raw.length)
    cover_spec = box.cover_thickness
    cover_width = box.width
    cover_theory_single = calc_plate_theory_single_weight(cover_spec, cover_width, raw.length)
    cover_theory_total = calc_plate_theory_total_weight(cover_theory_single, cover_total_count)

    cover_row = OutputRow(
        sequence=sequence,
        component_id=component_id,
        component_count=component_count,
        import_component_id=component_id,
        row_type="BOX盖",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BOX盖",
        section=raw.spec,
        spec=cover_spec,
        width=cover_width,
        length=raw.length,
        left_in="",
        right_in="",
        cut_length=raw.length,
        material=raw.material,
        quantity=cover_quantity,
        total_count=cover_total_count,
        total_length=cover_total_length,
        density=0.0,
        theory_single_weight=cover_theory_single,
        theory_total_weight=cover_theory_total,
        single_net_weight=0.0,
        total_net_weight=0.0,
        table_net_weight=0.0,
        single_gross_weight=0.0,
        total_gross_weight=0.0,
        table_gross_weight=0.0,
        single_area=0.0,
        total_area=0.0,
    )
    result.output_rows.append(cover_row)


def safe_float_val(value: str | float) -> float:
    """将字符串或数值安全转换为 float。"""
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0
