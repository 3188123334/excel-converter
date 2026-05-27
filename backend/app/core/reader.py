import logging
import re

from openpyxl import load_workbook

from app.core.models import ComponentInfo, RawRow
from app.core.utils import clean_text, is_blank, safe_float, safe_int

logger = logging.getLogger(__name__)

# 初始表表头列索引（0-based）
COL_PART_ID = 0  # 零件号
COL_SECTION = 1  # 截面型材
COL_LENGTH = 2  # 长度(mm)
COL_MATERIAL = 3  # 材质
COL_QUANTITY = 4  # 数量
COL_SINGLE_WEIGHT = 5  # 单重(kg)
COL_TOTAL_WEIGHT = 6  # 总重(kg)
COL_TOTAL_AREA = 7  # 总面积(m2)
COL_REMARK = 8  # 备注


def read_raw_excel(file_path: str) -> tuple[ComponentInfo, list[RawRow]]:
    """读取初始表，返回构件信息和零件数据行列表。

    第 1 行：构件信息标题
    第 2 行：原始表头
    第 3 行开始：零件数据
    最后一行：合计行（跳过）
    """
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb["初始表"]

    # 解析第 1 行构件信息
    row1 = list(next(ws.iter_rows(min_row=1, max_row=1, values_only=True)))
    component_info = _parse_component_info(row1)

    # 读取数据行（从第 3 行开始）
    rows: list[RawRow] = []
    for row_index, row in enumerate(ws.iter_rows(min_row=3, values_only=True), start=3):
        raw = _parse_row(row_index, row)
        if raw is not None:
            rows.append(raw)

    wb.close()
    logger.info("读取到 %d 行零件数据", len(rows))
    return component_info, rows


def _parse_component_info(row1: list) -> ComponentInfo:
    """从第 1 行解析构件号、构件数、构件重。

    示例文本：B7-4FD-ZL-19材  料  表构件数量：1构件总重：1739.26
    """
    # 拼接所有单元格文本
    full_text = " ".join(str(c) for c in row1 if c is not None)
    full_text = full_text.strip()
    raw_text = full_text

    # 解析构件号：取 "材  料  表" 前面的部分
    component_id = ""
    match = re.match(r"^(.*?)材", full_text)
    if match:
        component_id = match.group(1).strip()

    # 解析构件数量
    component_count = 0
    match = re.search(r"构件数量[：:]\s*(\d+)", full_text)
    if match:
        component_count = int(match.group(1))

    # 解析构件总重
    component_weight = 0.0
    match = re.search(r"构件总重[：:]\s*([\d.]+)", full_text)
    if match:
        component_weight = float(match.group(1))

    return ComponentInfo(
        component_id=component_id,
        component_count=component_count,
        component_weight=component_weight,
        title_raw=raw_text,
    )


def _parse_row(row_number: int, row: tuple) -> RawRow | None:
    """解析单行为 RawRow。"""
    values = list(row) + [None] * 20
    values = values[:20]

    part_id = clean_text(values[COL_PART_ID])
    section = clean_text(values[COL_SECTION])

    # 跳过合计行
    if "合计" in part_id or "合计" in section:
        return None

    # 主要字段都为空则跳过
    if is_blank(part_id) and is_blank(section):
        return None

    return RawRow(
        row_number=row_number,
        part_id=part_id,
        section=section,
        length=safe_float(values[COL_LENGTH]),
        material=clean_text(values[COL_MATERIAL]),
        quantity=safe_int(values[COL_QUANTITY]),
        single_weight=safe_float(values[COL_SINGLE_WEIGHT]),
        total_weight=safe_float(values[COL_TOTAL_WEIGHT]),
        total_area=safe_float(values[COL_TOTAL_AREA]),
        remark=clean_text(values[COL_REMARK]),
    )
