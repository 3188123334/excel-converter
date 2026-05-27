from dataclasses import dataclass, field
from typing import Any


@dataclass
class ComponentInfo:
    """从初始表第 1 行解析的构件信息。"""

    component_id: str  # 构件号
    component_count: int  # 构件数
    component_weight: float  # 构件重
    title_raw: str  # 第 1 行原始完整文本


@dataclass
class RawRow:
    """初始表零件数据行（第 3 行开始）。"""

    row_number: int  # 原始 Excel 行号（从 1 开始）
    part_id: str  # 零件号
    section: str  # 截面型材
    length: float  # 长度(mm)
    material: str  # 材质
    quantity: int  # 数量
    single_weight: float  # 单重(kg)
    total_weight: float  # 总重(kg)
    total_area: float  # 总面积(m2)
    remark: str  # 备注


@dataclass
class Part1Row:
    """part1 输出行。"""

    sequence: int  # 序号
    component_id: str  # 构件号
    component_count: int  # 构件数
    import_component_id: str  # 导入构件号
    team: str  # 班组
    row_type: str  # 类型
    part_id: str  # 零件号
    import_part_id: str  # 导入零件号
    section: str  # 截面型材
    spec: Any  # 规格（可能是数字或字符串）
    width: Any  # 宽度（可能是数字或 None）
    length: float  # 长度(mm)
    left_in: Any  # 左进（数字或 None）
    right_in: Any  # 右进（数字或 None）
    cut_length: Any  # 下料长度
    material: str  # 材质
    quantity: int  # 数量
    total_count: int  # 总数
    total_length: Any  # 总长
    density: Any  # 比重
    theory_single_weight: Any  # 理单重
    theory_total_weight: Any  # 理总重
    single_weight: Any  # 单重(kg)
    total_weight: Any  # 总重(kg)
    table_total_weight: Any  # 表总重
    total_area: Any  # 总面积(m2)
    remark: str  # 备注


@dataclass
class Part2Row:
    """part2 输出行。"""

    import_component_id: str  # 导入构件号
    import_part_id: str  # 导入零件号
    spec: Any  # 规格
    width: Any  # 宽度
    cut_length: Any  # 下料长度
    material: str  # 材质
    summary: int  # 汇总（= part1 总数）
    team: str  # 班组
    graphic: str  # 图形
    remark: str  # 备注
    file: str  # 文件


@dataclass
class Part3Row:
    """part3 输出行。"""

    sequence: int  # 序号
    component_id: str  # 构件号
    component_count: int  # 构件数
    component_weight: Any  # 构件重
    part_id: str  # 零件号（= 初始表第 1 行原始文本）
    section: str  # 截面型材
    length: Any  # 长度(mm)
    material: str  # 材质
    quantity: Any  # 数量
    single_weight: Any  # 单重(kg)
    total_weight: Any  # 总重(kg)
    total_area: Any  # 总面积(m2)
    remark: str  # 备注


@dataclass
class ParsedPLSpec:
    """PL 规格解析结果。"""

    thickness: float  # 厚度（规格）
    width: float  # 宽度
    original: str  # 原始规格字符串


@dataclass
class ParsedBHSpec:
    """BH 规格解析结果。"""

    height: float  # 高度
    flange_width: float  # 翼缘宽度
    web_thickness: float  # 腹板厚度
    flange_thickness: float  # 翼缘厚度
    original: str  # 原始规格字符串


@dataclass
class ParsedBOXSpec:
    """BOX 规格解析结果。"""

    height: float  # 高度
    width: float  # 宽度
    web_thickness: float  # 腹板厚度
    flange_thickness: float  # 翼板厚度
    original: str  # 原始规格字符串


@dataclass
class ParsedBTSpec:
    """BT 规格解析结果。"""

    height: float  # 高度
    flange_width: float  # 翼缘宽度
    web_thickness: float  # 腹板厚度
    flange_thickness: float  # 翼缘厚度
    original: str  # 原始规格字符串


@dataclass
class TransformWarning:
    """转换过程中的警告。"""

    row_number: int
    message: str


@dataclass
class TransformResult:
    """转换结果。"""

    part1_rows: list[Part1Row] = field(default_factory=list)
    part2_rows: list[Part2Row] = field(default_factory=list)
    part3_rows: list[Part3Row] = field(default_factory=list)
    warnings: list[TransformWarning] = field(default_factory=list)
