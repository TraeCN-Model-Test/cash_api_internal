"""报表生成API路由"""
from typing import Optional, List
from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from cashlog.models.db import get_db
from cashlog.services.report_service import ReportService

router = APIRouter(
    prefix="/reports",
    tags=["报表生成"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", summary="生成多维度收支报表", description="根据指定的时间维度、日期范围和分类生成收支报表")
def generate_report(
    time_dimension: str = Query("monthly", description="时间维度，可选值：daily, weekly, monthly, quarterly, custom"),
    start: Optional[str] = Query(None, description="自定义开始日期，格式：YYYY-MM-DD"),
    end: Optional[str] = Query(None, description="自定义结束日期，格式：YYYY-MM-DD"),
    categories: Optional[str] = Query(None, description="分类筛选，支持多分类英文逗号分隔"),
    db: Session = Depends(get_db)
):
    """
    生成多维度收支报表
    
    - **time_dimension**: 时间维度，可选值：daily, weekly, monthly, quarterly, custom
    - **start**: 自定义开始日期，格式：YYYY-MM-DD
    - **end**: 自定义结束日期，格式：YYYY-MM-DD
    - **categories**: 分类筛选，支持多分类英文逗号分隔
    """
    # 解析分类列表
    category_list = None
    if categories:
        category_list = [c.strip() for c in categories.split(",") if c.strip()]
        if not category_list:
            category_list = None
    
    report_data = ReportService.generate_report(
        db, 
        time_dimension=time_dimension, 
        start=start, 
        end=end, 
        categories=category_list
    )
    
    return report_data


@router.get("/monthly", summary="生成月度收支报表", description="生成指定月份的收支报表，兼容旧接口")
def generate_monthly_report(
    month: Optional[str] = Query(None, description="月份，格式：YYYY-MM，默认为当前月"),
    db: Session = Depends(get_db)
):
    """
    生成月度收支报表
    
    - **month**: 月份，格式：YYYY-MM，默认为当前月
    """
    report_data = ReportService.generate_monthly_report(db, month)
    return report_data