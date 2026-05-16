from fastapi import APIRouter, Depends
from typing import Optional
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user

router = APIRouter(prefix="/api/map", tags=["地图定位"])


@router.get("/customer-locations", response_model=dict)
def get_customer_locations(
    province: Optional[str] = None,
    city: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取客户地图位置数据"""
    from app.models import Customer

    query = db.query(Customer).filter(Customer.status == 1)

    if province:
        query = query.filter(Customer.province == province)
    if city:
        query = query.filter(Customer.city == city)
    if current_user["role"] == "sales":
        query = query.filter(Customer.owner_id == current_user["id"])

    customers = query.all()

    locations = []
    for c in customers:
        if c.province and c.city:
            locations.append({
                "id": c.id,
                "name": c.company_name,
                "province": c.province,
                "city": c.city,
                "address": c.address,
                "phone": c.phone,
                "contact_person": c.contact_person,
                "level": c.level,
                "status": c.status
            })

    return {"code": 200, "message": "success", "data": locations}


@router.get("/nearby-customers", response_model=dict)
def get_nearby_customers(
    longitude: float,
    latitude: float,
    radius: float = 10.0,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取附近客户(简化版,实际应使用GIS)"""
    from app.models import Customer

    customers = db.query(Customer).filter(Customer.status == 1).limit(50).all()

    nearby = []
    for c in customers:
        nearby.append({
            "id": c.id,
            "name": c.company_name,
            "address": c.address,
            "phone": c.phone,
            "distance": "未知"
        })

    return {"code": 200, "message": "success", "data": nearby[:20]}


@router.get("/visit-route", response_model=dict)
def get_visit_route(
    customer_ids: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取拜访路线规划"""
    from app.models import Customer

    ids = [int(x) for x in customer_ids.split(",")]
    customers = db.query(Customer).filter(Customer.id.in_(ids)).all()

    route = []
    for c in customers:
        route.append({
            "id": c.id,
            "name": c.company_name,
            "address": f"{c.province}{c.city}{c.address}",
            "contact": c.contact_person,
            "phone": c.phone
        })

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_locations": len(route),
            "route": route
        }
    }
