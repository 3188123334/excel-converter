import logging
import re

from app.core.models import ParsedBHSpec, ParsedBOXSpec, ParsedPLSpec
from app.core.utils import is_blank

logger = logging.getLogger(__name__)


def parse_pl_spec(spec: str) -> ParsedPLSpec | None:
    """解析 PL 规格。

    格式：PL厚度*宽度
    例如：PL8*96 -> 厚度=8, 宽度=96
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
    例如：BH300*200*8*14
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

    格式：BOX高度*宽度*腹板厚度*盖板厚度
    例如：BOX600*600*24*24
    """
    match = re.match(r"^BOX(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)\*(\d+\.?\d*)$", spec)
    if not match:
        return None
    return ParsedBOXSpec(
        height=float(match.group(1)),
        width=float(match.group(2)),
        web_thickness=float(match.group(3)),
        cover_thickness=float(match.group(4)),
        original=spec,
    )


def is_s_type_part(part_id: str) -> bool:
    """判断是否为 s 类现场散件。

    零件号包含 -s- 的为 s 类，例如 b7-s-47
    """
    if is_blank(part_id):
        return False
    return "-s-" in part_id.lower()


def is_profile_or_finished(spec: str) -> bool:
    """判断是否为型材或成品件。

    型材/成品件的特征：
    - 不是 PL 开头
    - 不是 BH 开头
    - 不是 BOX 开头
    例如：C5, HN350*175*7*11, HW200*200*8*12, L80*5
    """
    if is_blank(spec):
        return False
    upper = spec.upper()
    return not upper.startswith("PL") and not upper.startswith("BH") and not upper.startswith("BOX")
