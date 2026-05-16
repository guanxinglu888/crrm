from fastapi import APIRouter
from .quotation import router as quotation_router
from .product import router as product_router
from .workflow import router as workflow_router
from .follow_record import router as follow_record_router
from .map_location import router as map_router
from .excel_import import router as excel_router

# 创建统一的路由注册
router = APIRouter()

# 注册所有子路由
router.include_router(quotation_router)
router.include_router(product_router)
router.include_router(workflow_router)
router.include_router(follow_record_router)
router.include_router(map_router)
router.include_router(excel_router)
