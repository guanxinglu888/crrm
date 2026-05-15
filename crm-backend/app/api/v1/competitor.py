from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.competitor import Competitor, OpportunityCompetitor
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/competitor", tags=["竞争对手"])


class CompetitorCreate(BaseModel):
    name: str
    company: Optional[str] = None
    website: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    target_market: Optional[str] = None
    pricing: Optional[str] = None
    strengths: Optional[str] = None
    weaknesses: Optional[str] = None


class OpportunityCompetitorCreate(BaseModel):
    competitor_name: Optional[str] = None
    competitor_id: Optional[int] = None
    advantage: Optional[str] = None
    disadvantage: Optional[str] = None
    strategy: Optional[str] = None
    win_probability: Optional[int] = None
    price_level: Optional[str] = None


@router.get("/list", response_model=dict)
def get_competitor_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = "active",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(Competitor)

    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(
            or_(
                Competitor.name.like(f"%{escaped}%", escape='\\'),
                Competitor.company.like(f"%{escaped}%", escape='\\')
            )
        )
    if category:
        query = query.filter(Competitor.category == category)
    if status:
        query = query.filter(Competitor.status == status)

    total = query.count()
    items = query.order_by(Competitor.create_time.desc()).offset((page - 1) * size).limit(size).all()

    return {
        "code": 200,
        "message": "success",
        "data": {"total": total, "page": page, "size": size, "items": [i.to_dict() for i in items]}
    }


@router.post("/", response_model=dict)
def create_competitor(
    competitor: CompetitorCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    new_competitor = Competitor(
        name=competitor.name,
        company=competitor.company,
        website=competitor.website,
        description=competitor.description,
        category=competitor.category,
        target_market=competitor.target_market,
        pricing=competitor.pricing,
        strengths=competitor.strengths,
        weaknesses=competitor.weaknesses
    )
    db.add(new_competitor)
    db.commit()
    db.refresh(new_competitor)
    logger.info(f"用户 {current_user.get('username')} 添加竞争对手: {competitor.name}")
    return {"code": 200, "message": "添加成功", "data": new_competitor.to_dict()}


@router.put("/{competitor_id}", response_model=dict)
def update_competitor(
    competitor_id: int,
    name: Optional[str] = None,
    company: Optional[str] = None,
    website: Optional[str] = None,
    description: Optional[str] = None,
    category: Optional[str] = None,
    target_market: Optional[str] = None,
    pricing: Optional[str] = None,
    strengths: Optional[str] = None,
    weaknesses: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    competitor = db.query(Competitor).filter(Competitor.id == competitor_id).first()
    if not competitor:
        raise HTTPException(status_code=404, detail="竞争对手不存在")

    if name is not None: competitor.name = name
    if company is not None: competitor.company = company
    if website is not None: competitor.website = website
    if description is not None: competitor.description = description
    if category is not None: competitor.category = category
    if target_market is not None: competitor.target_market = target_market
    if pricing is not None: competitor.pricing = pricing
    if strengths is not None: competitor.strengths = strengths
    if weaknesses is not None: competitor.weaknesses = weaknesses
    if status is not None: competitor.status = status

    db.commit()
    db.refresh(competitor)
    return {"code": 200, "message": "更新成功", "data": competitor.to_dict()}


@router.delete("/{competitor_id}", response_model=dict)
def delete_competitor(
    competitor_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    competitor = db.query(Competitor).filter(Competitor.id == competitor_id).first()
    if not competitor:
        raise HTTPException(status_code=404, detail="竞争对手不存在")

    db.delete(competitor)
    db.commit()
    return {"code": 200, "message": "删除成功"}


@router.get("/opportunity/{opportunity_id}/competitors", response_model=dict)
def get_opportunity_competitors(
    opportunity_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    items = db.query(OpportunityCompetitor).filter(
        OpportunityCompetitor.opportunity_id == opportunity_id
    ).all()
    return {"code": 200, "message": "success", "data": [i.to_dict() for i in items]}


@router.post("/opportunity/{opportunity_id}/competitor", response_model=dict)
def add_opportunity_competitor(
    opportunity_id: int,
    competitor_data: OpportunityCompetitorCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    item = OpportunityCompetitor(
        opportunity_id=opportunity_id,
        competitor_name=competitor_data.competitor_name,
        competitor_id=competitor_data.competitor_id,
        advantage=competitor_data.advantage,
        disadvantage=competitor_data.disadvantage,
        strategy=competitor_data.strategy,
        win_probability=competitor_data.win_probability,
        price_level=competitor_data.price_level
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"code": 200, "message": "添加成功", "data": item.to_dict()}


@router.delete("/opportunity/competitor/{item_id}", response_model=dict)
def delete_opportunity_competitor(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    item = db.query(OpportunityCompetitor).filter(OpportunityCompetitor.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(item)
    db.commit()
    return {"code": 200, "message": "删除成功"}
