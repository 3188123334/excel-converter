import logging
import re

from app.core.models import ParsedBHSpec, ParsedBOXSpec, ParsedBTSpec, ParsedPLSpec
from app.core.utils import is_blank

logger = logging.getLogger(__name__)


def parse_pl_spec(spec: str) -> ParsedPLSpec | None:
    """解析 PL 规格。

    格式：PL厚度*宽度
    例如：PL10*143 -> 厚度=10, 宽度=143
    """
    match = re.match(r"^PL(\d+\.?\d*)\*(\d+\.?\d*)$", spec)
    if not match:
        return None
    return ParsedPLSpec(
        thickness=float(match.group(1)),
        width=float(match.group(2)),
        original=spec,
    )


def parse_bh_spec(spec: str) -> ParsedBHSpec | None:
    """解析 BH 规格。

    格式：BH高度*翼缘宽度*腹板厚度*翼缘厚度
    例如：BH650*300*14*24
    """
    match = re.match(r"^BH(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)$", spec)
    if not match:
        return None
    return ParsedBHSpec(
        height=float(match.group(1)),
        flange_width=float(match.group(2)),
        web_thickness=float(match.group(3)),
        flange_thickness=float(match.group(4)),
        original=spec,
    )


def parse_box_spec(spec: str) -> ParsedBOXSpec | None:
    """解析 BOX 规格。

    格式：BOX高度*宽度*腹板厚度*翼板厚度
    例如：BOX650*300*14*24
    """
    match = re.match(r"^BOX(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)$", spec)
    if not match:
        return None
    return ParsedBOXSpec(
        height=float(match.group(1)),
        width=float(match.group(2)),
        web_thickness=float(match.group(3)),
        flange_thickness=float(match.group(4)),
        original=spec,
    )


def parse_bt_spec(spec: str) -> ParsedBTSpec | None:
    """解析 BT 规格。

    格式：BT高度*翼缘宽度*腹板厚度*翼缘厚度
    例如：BT650*300*14*24
    """
    match = re.match(r"^BT(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)$", spec)
    if not match:
        return None
    return ParsedBTSpec(
        height=float(match.group(1)),
        flange_width=float(match.group(2)),
        web_thickness=float(match.group(3)),
        flange_thickness=float(match.group(4)),
        original=spec,
    )


def is_d8(section: str) -> bool:
    """判断截面型材是否为 D8。"""
    if is_blank(section):
        return False
    return section.strip().upper() == "D8"


def is_d19(section: str) -> bool:
    """判断截面型材是否为 D19（栓钉）。"""
    if is_blank(section):
        return False
    return section.strip().upper() == "D19"


def is_m20(section: str) -> bool:
    """判断截面型材是否为 M20（螺栓）。"""
    if is_blank(section):
        return False
    return section.strip().upper() == "M20"


def is_bolt(section: str) -> bool:
    """判断是否为螺栓类（M 开头 + 数字）。"""
    if is_blank(section):
        return False
    return bool(re.match(r"^M\d+", section.strip().upper()))


def is_stud(section: str) -> bool:
    """判断是否为栓钉类（D 开头 + 数字，排除 D8）。"""
    if is_blank(section):
        return False
    upper = section.strip().upper()
    return bool(re.match(r"^D\d+", upper)) and upper != "D8"
