from pathlib import Path

# 项目根目录（backend 的上级）
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"
SAMPLES_DIR = DATA_DIR / "samples"

# 允许的文件类型
ALLOWED_EXTENSIONS = {".xlsx", ".xls"}

# 输出 sheet 名称
OUTPUT_SHEETS = ["part1", "part2", "part3"]

# 输入 sheet 名称
INPUT_SHEET_NAME = "初始表"

# 原始 Excel 配置（初始表格式）
COMPONENT_INFO_ROW = 1  # 第 1 行是构件信息标题
HEADER_ROW = 2  # 第 2 行是表头
DATA_START_ROW = 3  # 第 3 行开始是数据


def ensure_dirs() -> None:
    """确保必要目录存在。"""
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
