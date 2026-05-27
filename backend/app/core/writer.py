import logging

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter

from app.core.models import Part1Row, Part2Row, Part3Row

logger = logging.getLogger(__name__)

# part1 表头 27 列
PART1_HEADERS = [
    "序号", "构件号", "构件数", "导入构件号", "班组", "类型",
    "零件号", "导入零件号", "截面型材", "规格", "宽度",
    "长度(mm)", "左进", "右进", "下料长度", "材质",
    "数量", "总数", "总长", "比重", "理单重", "理总重",
    "单重(kg)", "总重(kg)", "表总重", "总面积(m2)", "备注",
]

# part2 表头 11 列
PART2_HEADERS = [
    "导入构件号", "导入零件号", "规格", "宽度", "下料长度",
    "材质", "汇总", "班组", "图形", "备注", "文件",
]

# part3 表头 13 列
PART3_HEADERS = [
    "序号", "构件号", "构件数", "构件重", "零件号",
    "截面型材", "长度(mm)", "材质", "数量",
    "单重(kg)", "总重(kg)", "总面积(m2)", "备注",
]

PART1_COL_WIDTHS = {
    1: 6, 2: 14, 3: 8, 4: 14, 5: 6, 6: 8,
    7: 10, 8: 14, 9: 14, 10: 8, 11: 8,
    12: 10, 13: 6, 14: 6, 15: 10, 16: 8,
    17: 6, 18: 8, 19: 10, 20: 8, 21: 10, 22: 10,
    23: 10, 24: 10, 25: 10, 26: 12, 27: 8,
}

PART2_COL_WIDTHS = {
    1: 14, 2: 14, 3: 8, 4: 8, 5: 10,
    6: 8, 7: 8, 8: 6, 9: 6, 10: 8, 11: 8,
}

PART3_COL_WIDTHS = {
    1: 6, 2: 14, 3: 8, 4: 10, 5: 20,
    6: 14, 7: 10, 8: 8, 9: 8,
    10: 10, 11: 10, 12: 12, 13: 8,
}


def write_output_excel(
    part1_rows: list[Part1Row],
    part2_rows: list[Part2Row],
    part3_rows: list[Part3Row],
    output_path: str,
) -> None:
    """将 part1、part2、part3 写入 Excel 文件。"""
    wb = Workbook()
    # 默认创建的 sheet 先保留，后面重命名
    ws_part1 = wb.active
    ws_part1.title = "part1"

    ws_part2 = wb.create_sheet("part2")
    ws_part3 = wb.create_sheet("part3")

    # 写 part1
    _write_headers(ws_part1, PART1_HEADERS)
    for index, row in enumerate(part1_rows):
        _write_part1_data_row(ws_part1, index + 2, row)
    _set_column_widths(ws_part1, PART1_COL_WIDTHS)

    # 写 part2
    _write_headers(ws_part2, PART2_HEADERS)
    for index, row in enumerate(part2_rows):
        _write_part2_data_row(ws_part2, index + 2, row)
    _set_column_widths(ws_part2, PART2_COL_WIDTHS)

    # 写 part3
    _write_headers(ws_part3, PART3_HEADERS)
    for index, row in enumerate(part3_rows):
        _write_part3_data_row(ws_part3, index + 2, row)
    _set_column_widths(ws_part3, PART3_COL_WIDTHS)

    wb.save(output_path)
    logger.info("输出文件已保存: %s", output_path)


def _write_headers(ws, headers: list[str]) -> None:
    """写入表头行。"""
    header_font = Font(bold=True)
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = _thin_border()

    for col_index, col_name in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_index, value=col_name)
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border


def _write_part1_data_row(ws, row_number: int, row: Part1Row) -> None:
    """写入 part1 一行数据。"""
    values = [
        row.sequence,
        row.component_id,
        row.component_count,
        _none_to_empty(row.import_component_id),
        _none_to_empty(row.team),
        _none_to_empty(row.row_type),
        row.part_id,
        row.import_part_id,
        row.section,
        row.spec,
        row.width,
        row.length,
        row.left_in,
        row.right_in,
        row.cut_length,
        row.material,
        row.quantity,
        row.total_count,
        row.total_length,
        row.density,
        row.theory_single_weight,
        row.theory_total_weight,
        row.single_weight,
        row.total_weight,
        row.table_total_weight,
        row.total_area,
        _none_to_empty(row.remark),
    ]
    _write_values(ws, row_number, values)


def _write_part2_data_row(ws, row_number: int, row: Part2Row) -> None:
    """写入 part2 一行数据。"""
    values = [
        _none_to_empty(row.import_component_id),
        row.import_part_id,
        row.spec,
        row.width,
        row.cut_length,
        row.material,
        row.summary,
        _none_to_empty(row.team),
        _none_to_empty(row.graphic),
        _none_to_empty(row.remark),
        _none_to_empty(row.file),
    ]
    _write_values(ws, row_number, values)


def _write_part3_data_row(ws, row_number: int, row: Part3Row) -> None:
    """写入 part3 一行数据。"""
    values = [
        row.sequence,
        row.component_id,
        row.component_count,
        row.component_weight,
        row.part_id,
        row.section,
        row.length,
        _none_to_empty(row.material),
        row.quantity,
        row.single_weight,
        row.total_weight,
        row.total_area,
        _none_to_empty(row.remark),
    ]
    _write_values(ws, row_number, values)


def _write_values(ws, row_number: int, values: list) -> None:
    """写入一行值到工作表。"""
    thin_border = _thin_border()
    for col_index, value in enumerate(values, start=1):
        # None 写入为空字符串
        cell_value = "" if value is None else value
        cell = ws.cell(row=row_number, column=col_index, value=cell_value)
        cell.border = thin_border
        if isinstance(cell_value, (int, float)) and cell_value != "":
            cell.alignment = Alignment(horizontal="right")


def _set_column_widths(ws, widths: dict[int, int]) -> None:
    """设置列宽。"""
    for col_index, width in widths.items():
        ws.column_dimensions[get_column_letter(col_index)].width = width


def _thin_border() -> Border:
    """细边框样式。"""
    side = Side(style="thin")
    return Border(left=side, right=side, top=side, bottom=side)


def _none_to_empty(value) -> str:
    """None 转空字符串，其他原样返回。"""
    if value is None:
        return ""
    return value
