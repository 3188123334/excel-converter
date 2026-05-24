import logging

from app.core.reader import read_raw_excel
from app.core.transformer import transform_rows
from app.core.writer import write_output_excel

logger = logging.getLogger(__name__)


def convert_excel(input_path: str, output_path: str) -> list[dict]:
    """编排整个转换流程。

    返回警告列表。
    """
    # 1. 读取原始 Excel
    logger.info("开始读取: %s", input_path)
    raw_rows = read_raw_excel(input_path)

    if not raw_rows:
        logger.warning("未读取到有效数据行")

    # 2. 转换
    logger.info("开始转换")
    result = transform_rows(raw_rows)

    # 3. 写出
    logger.info("开始写入: %s", output_path)
    write_output_excel(result.output_rows, output_path)

    # 4. 记录警告
    for w in result.warnings:
        logger.warning("行 %d: %s", w.row_number, w.message)

    return [{"row_number": w.row_number, "message": w.message} for w in result.warnings]
