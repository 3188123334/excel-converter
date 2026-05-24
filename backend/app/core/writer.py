import logging

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.utils import get_column_letter

from app.config import OUTPUT_SHEET_NAME
from app.core.models import OutputRow

logger = logging.getLogger(__name__)

# 输出字段顺序，固定 29 列
OUTPUT_COLUMNS = [
    "序号",
    "构件编号",
    "构件数",
    "导入构件号",
    "类型",
    "零件号",
    "导入零件号",
    "截面型材",
    "规格",
    "宽度",
    "长度(mm)",
    "左进",
    "右进",
    "下料长度",
    "材质",
    "数量",
    "总数",
    "总长",
    "比重",
    "理单重",
    "理总重",
    "单净重(kg)",
    "总净重(kg)",
    "表净重",
    "单毛重(kg)",
    "总毛重(kg)",
    "表毛重",
    "单表面积(㎡)",
    "总表面积(㎡)",
]

# 列宽配置
COLUMN_WIDTHS = {
    1: 6,   # 序号
    2: 12,  # 构件编号
    3: 8,   # 构件数
    4: 12,  # 导入构件号
    5: 8,   # 类型
    6: 10,  # 零件号
    7: 12,  # 导入零件号
    8: 14,  # 截面型材
    9: 10,  # 规格
    10: 8,  # 宽度
    11: 10, # 长度(mm)
    12: 6,  # 左进
    13: 6,  # 右进
    14: 10, # 下料长度
    15: 8,  # 材质
    16: 6,  # 数量
    17: 8,  # 总数
    18: 10, # 总长
    19: 8,  # 比重
    20: 10, # 理单重
    21: 10, # 理总重
    22: 12, # 单净重
    23: 12, # 总净重
    24: 10, # 表净重
    25: 12, # 单毛重
    26: 12, # 总毛重
    27: 10, # 表毛重
    28: 14, # 单表面积
    29: 14, # 总表面积
}


def write_output_excel(output_rows: list[OutputRow], output_path: str) -> None:
    """将输出行列表写入 Excel 文件。"""
    wb = Workbook()
    ws = wb.active
    ws.title = OUTPUT_SHEET_NAME

    # 写入两行表头
    _write_headers(ws)

    # 写入数据行
    for index, row in enumerate(output_rows):
        data_row_number = index + 3  # 数据从第 3 行开始
        _write_data_row(ws, data_row_number, row)

    # 设置列宽
    _set_column_widths(ws)

    # 保存文件
    wb.save(output_path)
    logger.info("输出文件已保存: %s", output_path)


def _write_headers(ws) -> None:
    """写入两行表头。"""
    header_font = Font(bold=True)
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    for col_index, col_name in enumerate(OUTPUT_COLUMNS, start=1):
        # 第一行：字段说明（暂时和第二行一样）
        cell = ws.cell(row=1, column=col_index, value=col_name)
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border

        # 第二行：正式字段名
        cell = ws.cell(row=2, column=col_index, value=col_name)
        cell.font = header_font
        cell.alignment = header_alignment
        cell.border = thin_border


def _write_data_row(ws, row_number: int, row: OutputRow) -> None:
    """写入一行数据。"""
    values = [
        row.sequence,
        row.component_id,
        row.component_count,
        row.import_component_id,
        row.row_type,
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
        row.single_net_weight,
        row.total_net_weight,
        row.table_net_weight,
        row.single_gross_weight,
        row.total_gross_weight,
        row.table_gross_weight,
        row.single_area,
        row.total_area,
    ]

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    for col_index, value in enumerate(values, start=1):
        cell = ws.cell(row=row_number, column=col_index, value=value if value != 0.0 or col_index in (10, 19) else "")
        cell.border = thin_border
        # 数字列右对齐
        if isinstance(value, (int, float)) and value != "":
            cell.alignment = Alignment(horizontal="right")


def _set_column_widths(ws) -> None:
    """设置列宽。"""
    for col_index, width in COLUMN_WIDTHS.items():
        ws.column_dimensions[get_column_letter(col_index)].width = width
