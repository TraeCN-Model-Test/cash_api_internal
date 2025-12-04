"""待办事项API路由"""
from typing import Optional
from fastapi import APIRouter, Query, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from fastapi_pagination import Page, paginate
from cashlog.models.db import get_db
from cashlog.services.todo_service import TodoService
from cashlog.models.schemas import Todo, TodoCreate, TodoUpdate

router = APIRouter(
    prefix="/todos",
    tags=["待办事项"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", response_model=Page[Todo], summary="查询待办事项列表", description="根据条件查询待办事项列表，支持分页")
def get_todos(
    status: Optional[str] = Query(None, description="待办状态，可选值：todo, doing, done"),
    category: Optional[str] = Query(None, description="待办分类"),
    deadline_before: Optional[str] = Query(None, description="截止时间之前，格式：YYYY-MM-DD"),
    deadline_after: Optional[str] = Query(None, description="截止时间之后，格式：YYYY-MM-DD"),
    tags: Optional[str] = Query(None, description="标签，多个标签用逗号分隔"),
    db: Session = Depends(get_db)
):
    """
    查询待办事项列表
    
    - **status**: 待办状态，可选值：todo, doing, done
    - **category**: 待办分类
    - **deadline_before**: 截止时间之前，格式：YYYY-MM-DD
    - **deadline_after**: 截止时间之后，格式：YYYY-MM-DD
    - **tags**: 标签，多个标签用逗号分隔
    """
    filters = {}
    if status:
        filters["status"] = status
    if category:
        filters["category"] = category
    if deadline_before:
        filters["deadline_before"] = deadline_before
    if deadline_after:
        filters["deadline_after"] = deadline_after
    if tags:
        filters["tags"] = tags
    
    todos = TodoService.get_todos(db, **filters)
    return paginate(todos)


@router.get("/{todo_id}", response_model=Todo, summary="根据ID查询待办事项", description="根据ID查询单个待办事项的详细信息")
def get_todo_by_id(
    todo_id: int, 
    db: Session = Depends(get_db)
):
    """
    根据ID查询待办事项
    
    - **todo_id**: 待办事项ID
    """
    todo = TodoService.get_todo_by_id(db, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="待办事项不存在")
    return todo


@router.post("/", response_model=Todo, status_code=201, summary="创建新待办事项", description="创建新的待办事项")
def create_todo(
    todo_data: TodoCreate = Body(..., description="待办事项数据"),
    db: Session = Depends(get_db)
):
    """
    创建新待办事项
    
    - **content**: 待办内容（必填）
    - **category**: 待办分类（必填）
    - **tags**: 待办标签
    - **deadline**: 截止时间
    - **transaction_id**: 关联交易ID
    - **status**: 待办状态
    """
    try:
        # 将Pydantic模型转换为字典
        todo_dict = todo_data.model_dump()
        new_todo = TodoService.create_todo(db, todo_dict)
        return new_todo
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{todo_id}", response_model=Todo, summary="更新待办事项", description="根据ID更新待办事项的信息")
def update_todo(
    todo_id: int,
    todo_data: TodoUpdate = Body(..., description="更新的待办事项数据"),
    db: Session = Depends(get_db)
):
    """
    更新待办事项
    
    - **todo_id**: 待办事项ID
    - **content**: 待办内容
    - **category**: 待办分类
    - **tags**: 待办标签
    - **deadline**: 截止时间
    - **transaction_id**: 关联交易ID
    - **status**: 待办状态
    """
    try:
        # 将Pydantic模型转换为字典
        todo_dict = todo_data.model_dump()
        updated_todo = TodoService.update_todo(db, todo_id, todo_dict)
        return updated_todo
    except ValueError as e:
        if str(e).startswith("待办事项ID"):
            raise HTTPException(status_code=404, detail="待办事项不存在")
        else:
            raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{todo_id}", status_code=204, summary="删除待办事项", description="根据ID删除待办事项")
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db)
):
    """
    删除待办事项
    
    - **todo_id**: 待办事项ID
    """
    try:
        TodoService.delete_todo(db, todo_id)
    except ValueError as e:
        if str(e).startswith("待办事项ID"):
            raise HTTPException(status_code=404, detail="待办事项不存在")
        else:
            raise HTTPException(status_code=400, detail=str(e))