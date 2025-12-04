"""数据备份与恢复API路由"""
from typing import Optional
from fastapi import APIRouter, Query, File, UploadFile, HTTPException
from cashlog.services.data_service import DataService

router = APIRouter(
    prefix="/data",
    tags=["数据备份与恢复"],
    responses={404: {"description": "Not found"}},
)


@router.post("/backup", summary="创建数据库备份", description="创建数据库备份文件，支持指定输出路径和强制覆盖")
def create_backup(
    output_path: Optional[str] = Query(None, description="指定备份文件路径（含文件名，后缀.db）"),
    overwrite: bool = Query(False, description="强制覆盖已有备份文件")
):
    """
    创建数据库备份
    
    - **output_path**: 指定备份文件路径（含文件名，后缀.db）
    - **overwrite**: 强制覆盖已有备份文件
    """
    try:
        backup_path = DataService.create_backup(output_path=output_path, overwrite=overwrite)
        return {
            "status": "success",
            "message": "数据库备份成功",
            "backup_path": backup_path
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"备份失败: {str(e)}")


@router.post("/restore", summary="从备份文件恢复数据库", description="从指定的备份文件恢复数据库，支持恢复前自动备份当前数据")
def restore_backup(
    input_file: UploadFile = File(..., description="备份文件（SQLite数据库文件，后缀.db）"),
    backup_current: bool = Query(True, description="恢复前自动备份当前数据库"),
    confirm: bool = Query(True, description="确认恢复操作")
):
    """
    从备份文件恢复数据库
    
    - **input_file**: 备份文件（SQLite数据库文件，后缀.db）
    - **backup_current**: 恢复前自动备份当前数据库
    - **confirm**: 确认恢复操作
    """
    # 验证文件类型
    if not input_file.filename.endswith(".db"):
        raise HTTPException(status_code=400, detail="备份文件必须以.db为后缀")
    
    try:
        # 保存上传的备份文件到临时目录
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as tmp_file:
            tmp_file.write(input_file.file.read())
            temp_input_path = tmp_file.name
        
        # 执行恢复操作
        result = DataService.restore_backup(
            input_path=temp_input_path,
            backup_current=backup_current,
            confirm=confirm
        )
        
        # 清理临时文件
        import os
        os.unlink(temp_input_path)
        
        return {
            "status": "success",
            "message": "数据库恢复成功",
            "restored_from": result["restored_from"],
            "current_backup_path": result.get("current_backup_path"),
            "before_stats": result.get("before_stats"),
            "after_stats": result.get("after_stats")
        }
    except Exception as e:
        # 清理临时文件（如果存在）
        try:
            if 'temp_input_path' in locals() and os.path.exists(temp_input_path):
                os.unlink(temp_input_path)
        except:
            pass
        
        raise HTTPException(status_code=500, detail=f"恢复失败: {str(e)}")