from dataclasses import dataclass, field


@dataclass
class RawRow:
    """原始 Excel 读取的一行数据。"""

    row_number: int  # 原始 Excel 行号（从 1 开始）
    batch: str  # 批次
    component_id: str  # 构件编号
    part_id: str  # 零件号
    spec: str  # 规格
    length: float  # 长度(mm)
    material: str  # 材质
    quantity: int  # 数量
    single_net_weight: float  # 单净重(kg)
    total_net_weight: float  # 总净重(kg)
    single_gross_weight: float  # 单毛重(kg)
    total_gross_weight: float  # 总毛重(kg)
    single_area: float  # 单表面积(㎡)
    total_area: float  # 总表面积(㎡)


@dataclass
class OutputRow:
    """输出 Excel 的一行数据。"""

    sequence: int  # 序号
    component_id: str  # 构件编号
    component_count: int  # 构件数
    import_component_id: str  # 导入构件号
    row_type: str  # 类型
    part_id: str  # 零件号
    import_part_id: str  # 导入零件号
    section: str  # 截面型材
    spec: str  # 规格
    width: float  # 宽度
    length: float  # 长度(mm)
    left_in: str  # 左进
    right_in: str  # 右进
    cut_length: float  # 下料长度
    material: str  # 材质
    quantity: int  # 数量
    total_count: int  # 总数
    total_length: float  # 总长
    density: float  # 比重
    theory_single_weight: float  # 理单重
    theory_total_weight: float  # 理总重
    single_net_weight: float  # 单净重(kg)
    total_net_weight: float  # 总净重(kg)
    table_net_weight: float  # 表净重
    single_gross_weight: float  # 单毛重(kg)
    total_gross_weight: float  # 总毛重(kg)
    table_gross_weight: float  # 表毛重
    single_area: float  # 单表面积(㎡)
    total_area: float  # 总表面积(㎡)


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
    cover_thickness: float  # 盖板厚度
    original: str  # 原始规格字符串


# s 类现场散件比重表
SECTION_WEIGHT_TABLE: dict[str, float] = {
    "6*30": 1.413,
}


@dataclass
class TransformWarning:
    """转换过程中的警告。"""

    row_number: int
    message: str


@dataclass
class TransformResult:
    """转换结果。"""

    output_rows: list[OutputRow] = field(default_factory=list)
    warnings: list[TransformWarning] = field(default_factory=list)
