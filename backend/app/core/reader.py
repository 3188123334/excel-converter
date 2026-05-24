import logging

from openpyxl import load_workbook

from app.config import DATA_START_ROW, HEADER_ROW
from app.core.models import RawRow
from app.core.utils import clean_text, is_blank, safe_float, safe_int

logger = logging.getLogger(__name__)


def read_raw_excel(file_path: str) -> list[RawRow]:
    """读取原始 Excel，返回数据行列表。

    第 1-5 行为说明信息，第 6 行为表头，第 7 行开始读取数据。
    """
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb.active

    rows: list[RawRow] = []

    for row_index, row in enumerate(ws.iter_rows(min_row=DATA_START_ROW, values_only=True), start=DATA_START_ROW):
        raw = _parse_row(row_index, row)
        if raw is not None:
            rows.append(raw)

    wb.close()
    logger.info("读取到 %d 行数据", len(rows))
    return rows


def _parse_row(row_number: int, row: tuple) -> RawRow | None:
    """解析单行为 RawRow。"""
    # 补齐列数，原始表头有 17 列
    values = list(row) + [None] * 20
    values = values[:20]

    batch = clean_text(values[0])
    component_id = clean_text(values[1])
    part_id = clean_text(values[2])
    spec = clean_text(values[3])

    # 主要字段都为空则跳过
    if is_blank(batch) and is_blank(component_id) and is_blank(part_id) and is_blank(spec):
        return None

    return RawRow(
        row_number=row_number,
        batch=batch,
        component_id=component_id,
        part_id=part_id,
        spec=spec,
        length=safe_float(values[4]),
        material=clean_text(values[5]),
        quantity=safe_int(values[6]),
        single_net_weight=safe_float(values[7]),
        total_net_weight=safe_float(values[8]),
        single_gross_weight=safe_float(values[9]),
        total_gross_weight=safe_float(values[10]),
        single_area=safe_float(values[11]),
        total_area=safe_float(values[12]),
    )
