import logging

from app.core.reader import read_raw_excel
from app.core.transformer import transform_rows
from app.core.writer import write_output_excel

logger = logging.getLogger(__name__)


def convert_excel(input_path: str, output_path: str) -> list[dict]:
    """编排整个转换流程。

    返回警告列表。
    """
    # 1. 读取初始表
    logger.info("开始读取: %s", input_path)
    component_info, raw_rows = read_raw_excel(input_path)

    if not raw_rows:
        logger.warning("未读取到有效数据行")

    logger.info("构件号: %s, 构件数: %d", component_info.component_id, component_info.component_count)

    # 2. 转换
    logger.info("开始转换")
    result = transform_rows(component_info, raw_rows)

    # 3. 写出 part1/part2/part3
    logger.info("开始写入: %s", output_path)
    write_output_excel(result.part1_rows, result.part2_rows, result.part3_rows, output_path)

    # 4. 记录警告
    for w in result.warnings:
        logger.warning("行 %d: %s", w.row_number, w.message)

    return [{"row_number": w.row_number, "message": w.message} for w in result.warnings]
