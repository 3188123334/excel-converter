import logging
import os

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.config import ALLOWED_EXTENSIONS, INPUT_DIR, OUTPUT_DIR
from app.core.utils import ensure_dir, make_safe_filename
from app.services.convert_service import convert_excel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.post("/convert")
async def convert(file: UploadFile = File(...)):
    """上传 Excel 并转换。"""
    # 校验文件格式
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}，仅支持 {ALLOWED_EXTENSIONS}")

    # 确保目录存在
    ensure_dir(INPUT_DIR)
    ensure_dir(OUTPUT_DIR)

    # 保存上传文件
    input_filename = f"input_{make_safe_filename(file.filename or 'unknown')}"
    input_path = INPUT_DIR / input_filename
    with open(input_path, "wb") as f:
        content = await file.read()
        f.write(content)

    logger.info("文件已保存: %s", input_path)

    # 生成输出路径
    output_filename = make_safe_filename(file.filename or "unknown")
    output_path = OUTPUT_DIR / output_filename

    # 执行转换
    try:
        warnings = convert_excel(str(input_path), str(output_path))
    except Exception as e:
        logger.error("转换失败: %s", e)
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")

    return {
        "success": True,
        "filename": output_filename,
        "download_url": f"/api/download/{output_filename}",
        "warnings": warnings,
    }


@router.get("/download/{filename}")
async def download(filename: str):
    """下载转换后的 Excel 文件。"""
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(path=str(file_path), filename=filename, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
