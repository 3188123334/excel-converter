import logging

from app.core.calculator import (
    calc_cut_length,
    calc_d8_unit_weight,
    calc_plate_unit_weight,
    calc_table_total_weight,
    calc_total_count,
    calc_total_length,
    round_2,
)
from app.core.models import (
    ComponentInfo,
    ParsedBHSpec,
    ParsedBOXSpec,
    ParsedBTSpec,
    ParsedPLSpec,
    Part1Row,
    Part2Row,
    Part3Row,
    RawRow,
    TransformResult,
)
from app.core.parser import is_d8, is_d19, is_m20, parse_bh_spec, parse_box_spec, parse_bt_spec, parse_pl_spec
from app.core.utils import is_blank

logger = logging.getLogger(__name__)


def transform_rows(component_info: ComponentInfo, raw_rows: list[RawRow]) -> TransformResult:
    """转换主逻辑：生成 part1、part2、part3 数据。"""
    result = TransformResult()

    part1_sequence = 0

    # 按原始顺序收集 part1 行，同时分类用于 part2
    split_part1_rows: list[Part1Row] = []  # 拆分件
    normal_part1_rows: list[Part1Row] = []  # 普通 PL（用于 part2）
    main_part1_rows: list[Part1Row] = []  # PL + 拆分件（按原始顺序）
    d19_rows: list[Part1Row] = []  # 栓钉 D19
    d8_rows: list[Part1Row] = []  # D8
    m20_rows: list[Part1Row] = []  # 螺栓 M20

    for raw in raw_rows:
        section = raw.section
        part1_sequence += 1

        # BH 拆分
        bh = parse_bh_spec(section)
        if bh:
            web_row, cover_row = _handle_bh(raw, bh, component_info)
            web_row.sequence = part1_sequence
            cover_row.sequence = part1_sequence
            split_part1_rows.append(web_row)
            split_part1_rows.append(cover_row)
            main_part1_rows.append(web_row)
            main_part1_rows.append(cover_row)
            continue

        # BOX 拆分
        box = parse_box_spec(section)
        if box:
            web_row, cover_row = _handle_box(raw, box, component_info)
            web_row.sequence = part1_sequence
            cover_row.sequence = part1_sequence
            split_part1_rows.append(web_row)
            split_part1_rows.append(cover_row)
            main_part1_rows.append(web_row)
            main_part1_rows.append(cover_row)
            continue

        # BT 拆分
        bt = parse_bt_spec(section)
        if bt:
            web_row, cover_row = _handle_bt(raw, bt, component_info)
            web_row.sequence = part1_sequence
            cover_row.sequence = part1_sequence
            split_part1_rows.append(web_row)
            split_part1_rows.append(cover_row)
            main_part1_rows.append(web_row)
            main_part1_rows.append(cover_row)
            continue

        # D19（放最后）
        if is_d19(section):
            row = _handle_d19(raw, component_info)
            row.sequence = part1_sequence
            d19_rows.append(row)
            continue

        # D8（放倒数第二）
        if is_d8(section):
            row = _handle_d8(raw, component_info)
            row.sequence = part1_sequence
            d8_rows.append(row)
            continue

        # M20（放倒数第三）
        if is_m20(section):
            row = _handle_m20(raw, component_info)
            row.sequence = part1_sequence
            m20_rows.append(row)
            continue

        # 普通零件
        row = _handle_normal(raw, component_info)
        row.sequence = part1_sequence
        normal_part1_rows.append(row)
        main_part1_rows.append(row)

    # part1 行顺序：PL+拆分件(原始顺序) → D19 → D8 → M20
    result.part1_rows = main_part1_rows + d19_rows + d8_rows + m20_rows

    # part2：只包含可下料板件（拆分件 + 普通 PL），排除 D8/D19/M20
    all_plate_rows = split_part1_rows + normal_part1_rows

    # part2 排序：拆分件腹翼在前，普通 PL 按导入零件号排序
    split_for_part2 = [r for r in split_part1_rows]
    normal_for_part2 = sorted(normal_part1_rows, key=lambda r: r.import_part_id or "")

    for p1 in split_for_part2 + normal_for_part2:
        result.part2_rows.append(Part2Row(
            import_component_id=p1.import_component_id,
            import_part_id=p1.import_part_id,
            spec=p1.spec,
            width=p1.width,
            cut_length=p1.cut_length,
            material=p1.material,
            summary=p1.total_count,
            team="",
            graphic="",
            remark="",
            file="",
        ))

    # part3：只输出一行构件汇总
    result.part3_rows.append(Part3Row(
        sequence=1,
        component_id=component_info.component_id,
        component_count=component_info.component_count,
        component_weight=round(float(component_info.component_weight), 2) if component_info.component_weight else None,
        part_id=component_info.title_raw,
        section=None,
        length=None,
        material=None,
        quantity=None,
        single_weight=None,
        total_weight=None,
        total_area=None,
        remark=None,
    ))

    logger.info("转换完成: part1=%d行, part2=%d行, part3=%d行", len(result.part1_rows), len(result.part2_rows), len(result.part3_rows))
    return result


def _handle_normal(raw: RawRow, info: ComponentInfo) -> Part1Row:
    """处理普通零件。"""
    total_count = calc_total_count(info.component_count, raw.quantity)
    total_length = calc_total_length(total_count, raw.length)
    cut_length = calc_cut_length(raw.length)

    spec_value = raw.section
    width_value = None
    density_value = None
    theory_single = None
    theory_total = None

    pl = parse_pl_spec(raw.section)
    if pl:
        spec_value = pl.thickness
        width_value = pl.width
        raw_theory = calc_plate_unit_weight(pl.thickness, pl.width, cut_length or 0)
        theory_single = round_2(raw_theory)
        theory_total = round_2(raw_theory * total_count)

    table_total_weight = calc_table_total_weight(raw.total_weight, info.component_count)

    return Part1Row(
        sequence=0,  # 后续统一编号
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id="",
        team="",
        row_type="",
        part_id=raw.part_id,
        import_part_id=raw.part_id,
        section=raw.section,
        spec=spec_value,
        width=width_value,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cut_length,
        material=raw.material,
        quantity=raw.quantity,
        total_count=total_count,
        total_length=total_length,
        density=density_value,
        theory_single_weight=theory_single,
        theory_total_weight=theory_total,
        single_weight=raw.single_weight if raw.single_weight else None,
        total_weight=raw.total_weight if raw.total_weight else None,
        table_total_weight=table_total_weight,
        total_area=raw.total_area if raw.total_area else None,
        remark="",
    )


def _handle_bh(raw: RawRow, bh: ParsedBHSpec, info: ComponentInfo) -> tuple[Part1Row, Part1Row]:
    """处理 BH 拆分：BH腹 + BH翼。"""
    # === BH腹 ===
    web_quantity = raw.quantity
    web_total_count = calc_total_count(info.component_count, web_quantity)
    web_total_length = calc_total_length(web_total_count, raw.length)
    web_spec = bh.web_thickness
    web_width = bh.height - 2 * bh.flange_thickness
    web_cut_length = calc_cut_length(raw.length)
    web_theory_single = calc_plate_unit_weight(web_spec, web_width, web_cut_length or 0)
    web_theory_total = round_2(web_theory_single * web_total_count)
    web_theory_single = round_2(web_theory_single)
    web_table_total = calc_table_total_weight(raw.total_weight, info.component_count)

    web_row = Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id=info.component_id,
        team="",
        row_type="BH腹",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BH腹",
        section=raw.section,
        spec=web_spec,
        width=web_width,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=web_cut_length,
        material=raw.material,
        quantity=web_quantity,
        total_count=web_total_count,
        total_length=web_total_length,
        density=None,
        theory_single_weight=web_theory_single,
        theory_total_weight=web_theory_total,
        single_weight=raw.single_weight if raw.single_weight else None,
        total_weight=raw.total_weight if raw.total_weight else None,
        table_total_weight=web_table_total,
        total_area=raw.total_area if raw.total_area else None,
        remark="",
    )

    # === BH翼 ===
    cover_quantity = raw.quantity * 2
    cover_total_count = calc_total_count(info.component_count, cover_quantity)
    cover_total_length = calc_total_length(cover_total_count, raw.length)
    cover_spec = bh.flange_thickness
    cover_width = bh.flange_width
    cover_cut_length = calc_cut_length(raw.length)
    cover_theory_single = calc_plate_unit_weight(cover_spec, cover_width, cover_cut_length or 0)
    cover_theory_total = round_2(cover_theory_single * cover_total_count)
    cover_theory_single = round_2(cover_theory_single)

    cover_row = Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id=info.component_id,
        team="",
        row_type="BH翼",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BH翼",
        section=raw.section,
        spec=cover_spec,
        width=cover_width,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cover_cut_length,
        material=raw.material,
        quantity=cover_quantity,
        total_count=cover_total_count,
        total_length=cover_total_length,
        density=None,
        theory_single_weight=cover_theory_single,
        theory_total_weight=cover_theory_total,
        single_weight=None,
        total_weight=None,
        table_total_weight=0,
        total_area=None,
        remark="",
    )

    return web_row, cover_row


def _handle_box(raw: RawRow, box: ParsedBOXSpec, info: ComponentInfo) -> tuple[Part1Row, Part1Row]:
    """处理 BOX 拆分：BOX腹 + BOX翼。"""
    # === BOX腹 ===
    web_quantity = raw.quantity * 2
    web_total_count = calc_total_count(info.component_count, web_quantity)
    web_total_length = calc_total_length(web_total_count, raw.length)
    web_spec = box.web_thickness
    web_width = box.height - 2 * box.flange_thickness
    web_cut_length = calc_cut_length(raw.length)
    web_theory_single = calc_plate_unit_weight(web_spec, web_width, web_cut_length or 0)
    web_theory_total = round_2(web_theory_single * web_total_count)
    web_theory_single = round_2(web_theory_single)
    web_table_total = calc_table_total_weight(raw.total_weight, info.component_count)

    web_row = Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id=info.component_id,
        team="",
        row_type="BOX腹",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BOX腹",
        section=raw.section,
        spec=web_spec,
        width=web_width,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=web_cut_length,
        material=raw.material,
        quantity=web_quantity,
        total_count=web_total_count,
        total_length=web_total_length,
        density=None,
        theory_single_weight=web_theory_single,
        theory_total_weight=web_theory_total,
        single_weight=raw.single_weight if raw.single_weight else None,
        total_weight=raw.total_weight if raw.total_weight else None,
        table_total_weight=web_table_total,
        total_area=raw.total_area if raw.total_area else None,
        remark="",
    )

    # === BOX翼 ===
    cover_quantity = raw.quantity * 2
    cover_total_count = calc_total_count(info.component_count, cover_quantity)
    cover_total_length = calc_total_length(cover_total_count, raw.length)
    cover_spec = box.flange_thickness
    cover_width = box.width
    cover_cut_length = calc_cut_length(raw.length)
    cover_theory_single = calc_plate_unit_weight(cover_spec, cover_width, cover_cut_length or 0)
    cover_theory_total = round_2(cover_theory_single * cover_total_count)
    cover_theory_single = round_2(cover_theory_single)

    cover_row = Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id=info.component_id,
        team="",
        row_type="BOX翼",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BOX翼",
        section=raw.section,
        spec=cover_spec,
        width=cover_width,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cover_cut_length,
        material=raw.material,
        quantity=cover_quantity,
        total_count=cover_total_count,
        total_length=cover_total_length,
        density=None,
        theory_single_weight=cover_theory_single,
        theory_total_weight=cover_theory_total,
        single_weight=None,
        total_weight=None,
        table_total_weight=0,
        total_area=None,
        remark="",
    )

    return web_row, cover_row


def _handle_bt(raw: RawRow, bt: ParsedBTSpec, info: ComponentInfo) -> tuple[Part1Row, Part1Row]:
    """处理 BT 拆分：BT腹 + BT翼。

    注意：BT翼数量 = 原始数量（不乘2），与 BH/BOX 不同。
    BT腹宽度 = 高度 - 翼缘厚度（不是减2倍）。
    """
    # === BT腹 ===
    web_quantity = raw.quantity
    web_total_count = calc_total_count(info.component_count, web_quantity)
    web_total_length = calc_total_length(web_total_count, raw.length)
    web_spec = bt.web_thickness
    web_width = bt.height - bt.flange_thickness  # BT: 减1倍翼缘厚度
    web_cut_length = calc_cut_length(raw.length)
    web_theory_single = calc_plate_unit_weight(web_spec, web_width, web_cut_length or 0)
    web_theory_total = round_2(web_theory_single * web_total_count)
    web_theory_single = round_2(web_theory_single)
    web_table_total = calc_table_total_weight(raw.total_weight, info.component_count)

    web_row = Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id=info.component_id,
        team="",
        row_type="BT腹",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BT腹",
        section=raw.section,
        spec=web_spec,
        width=web_width,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=web_cut_length,
        material=raw.material,
        quantity=web_quantity,
        total_count=web_total_count,
        total_length=web_total_length,
        density=None,
        theory_single_weight=web_theory_single,
        theory_total_weight=web_theory_total,
        single_weight=raw.single_weight if raw.single_weight else None,
        total_weight=raw.total_weight if raw.total_weight else None,
        table_total_weight=web_table_total,
        total_area=raw.total_area if raw.total_area else None,
        remark="",
    )

    # === BT翼 ===
    cover_quantity = raw.quantity  # BT翼数量 = 原始数量（不乘2）
    cover_total_count = calc_total_count(info.component_count, cover_quantity)
    cover_total_length = calc_total_length(cover_total_count, raw.length)
    cover_spec = bt.flange_thickness
    cover_width = bt.flange_width
    cover_cut_length = calc_cut_length(raw.length)
    cover_theory_single = calc_plate_unit_weight(cover_spec, cover_width, cover_cut_length or 0)
    cover_theory_total = round_2(cover_theory_single * cover_total_count)
    cover_theory_single = round_2(cover_theory_single)

    cover_row = Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id=info.component_id,
        team="",
        row_type="BT翼",
        part_id=raw.part_id,
        import_part_id=f"{raw.part_id}BT翼",
        section=raw.section,
        spec=cover_spec,
        width=cover_width,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cover_cut_length,
        material=raw.material,
        quantity=cover_quantity,
        total_count=cover_total_count,
        total_length=cover_total_length,
        density=None,
        theory_single_weight=cover_theory_single,
        theory_total_weight=cover_theory_total,
        single_weight=None,
        total_weight=None,
        table_total_weight=0,
        total_area=None,
        remark="",
    )

    return web_row, cover_row


def _handle_d8(raw: RawRow, info: ComponentInfo) -> Part1Row:
    """处理 D8。"""
    total_count = calc_total_count(info.component_count, raw.quantity)
    total_length = calc_total_length(total_count, raw.length)
    cut_length = calc_cut_length(raw.length)
    theory_single = calc_d8_unit_weight(cut_length or 0)
    theory_total = round_2(theory_single * total_count)
    theory_single = round_2(theory_single)
    table_total_weight = calc_table_total_weight(raw.total_weight, info.component_count)

    return Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id="",
        team="",
        row_type="",
        part_id=raw.part_id,
        import_part_id=raw.part_id,
        section=raw.section,
        spec="D8",
        width=None,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cut_length,
        material=raw.material,
        quantity=raw.quantity,
        total_count=total_count,
        total_length=total_length,
        density=0.395,
        theory_single_weight=theory_single,
        theory_total_weight=theory_total,
        single_weight=raw.single_weight if raw.single_weight else None,
        total_weight=raw.total_weight if raw.total_weight else None,
        table_total_weight=table_total_weight,
        total_area=raw.total_area if raw.total_area else None,
        remark="",
    )


def _handle_d19(raw: RawRow, info: ComponentInfo) -> Part1Row:
    """处理 D19 栓钉。"""
    total_count = calc_total_count(info.component_count, raw.quantity)
    total_length = calc_total_length(total_count, raw.length)
    cut_length = calc_cut_length(raw.length)

    return Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id="",
        team="",
        row_type="",
        part_id=raw.part_id,
        import_part_id=raw.part_id,
        section=raw.section,
        spec="D19",
        width=None,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cut_length,
        material=raw.material,
        quantity=raw.quantity,
        total_count=total_count,
        total_length=total_length,
        density=None,
        theory_single_weight=None,
        theory_total_weight=None,
        single_weight=None,
        total_weight=None,
        table_total_weight=None,
        total_area=None,
        remark="",
    )


def _handle_m20(raw: RawRow, info: ComponentInfo) -> Part1Row:
    """处理 M20 螺栓。"""
    total_count = calc_total_count(info.component_count, raw.quantity)
    total_length = calc_total_length(total_count, raw.length)
    cut_length = calc_cut_length(raw.length)

    return Part1Row(
        sequence=0,
        component_id=info.component_id,
        component_count=info.component_count,
        import_component_id="",
        team="",
        row_type="",
        part_id=raw.part_id,
        import_part_id=raw.part_id,
        section=raw.section,
        spec="M20",
        width=None,
        length=raw.length,
        left_in=None,
        right_in=None,
        cut_length=cut_length,
        material=raw.material,
        quantity=raw.quantity,
        total_count=total_count,
        total_length=total_length,
        density=None,
        theory_single_weight=None,
        theory_total_weight=None,
        single_weight=None,
        total_weight=None,
        table_total_weight=None,
        total_area=None,
        remark="",
    )
