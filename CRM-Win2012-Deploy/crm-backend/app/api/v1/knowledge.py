from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.knowledge import KnowledgeArticle, KnowledgeComment
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/knowledge", tags=["知识库"])


class ArticleCreate(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    article_type: str = "article"
    product_id: Optional[int] = None
    is_published: int = 1
    is_featured: int = 0


@router.get("/", response_model=dict)
@router.get("/article/list", response_model=dict)
def get_article_list(
    page: int = 1,
    size: int = 20,
    keyword: Optional[str] = None,
    category: Optional[str] = None,
    article_type: Optional[str] = None,
    product_id: Optional[int] = None,
    is_published: Optional[int] = 1,
    is_featured: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    from sqlalchemy import or_
    query = db.query(KnowledgeArticle)

    if keyword:
        escaped = keyword.replace('%', '\\%').replace('_', '\\_')
        query = query.filter(
            or_(
                KnowledgeArticle.title.like(f"%{escaped}%", escape='\\'),
                KnowledgeArticle.content.like(f"%{escaped}%", escape='\\'),
                KnowledgeArticle.summary.like(f"%{escaped}%", escape='\\')
            )
        )
    if category:
        query = query.filter(KnowledgeArticle.category == category)
    if article_type:
        query = query.filter(KnowledgeArticle.article_type == article_type)
    if product_id:
        query = query.filter(KnowledgeArticle.product_id == product_id)
    if is_published is not None:
        query = query.filter(KnowledgeArticle.is_published == is_published)
    if is_featured is not None:
        query = query.filter(KnowledgeArticle.is_featured == (1 if is_featured else 0))

    total = query.count()
    items = query.order_by(
        KnowledgeArticle.is_top.desc(),
        KnowledgeArticle.create_time.desc()
    ).offset((page - 1) * size).limit(size).all()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "page": page,
            "size": size,
            "items": [item.to_dict() for item in items]
        }
    }


@router.get("/article/stats", response_model=dict)
def get_article_stats(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    total = db.query(KnowledgeArticle).filter(KnowledgeArticle.is_published == 1).count()
    total_views = db.query(KnowledgeArticle).filter(KnowledgeArticle.is_published == 1).with_entities(
        func.sum(KnowledgeArticle.view_count)
    ).scalar() or 0
    featured = db.query(KnowledgeArticle).filter(
        KnowledgeArticle.is_published == 1,
        KnowledgeArticle.is_featured == 1
    ).count()

    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "total_views": total_views,
            "featured": featured
        }
    }


@router.get("/article/{article_id}", response_model=dict)
def get_article_detail(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    article = db.query(KnowledgeArticle).filter(KnowledgeArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")

    article.view_count = (article.view_count or 0) + 1
    db.commit()

    result = article.to_dict()
    comments = db.query(KnowledgeComment).filter(
        KnowledgeComment.article_id == article_id,
        KnowledgeComment.parent_id == None
    ).order_by(KnowledgeComment.create_time.desc()).all()
    result["comments"] = [c.to_dict() for c in comments]

    return {"code": 200, "message": "success", "data": result}


@router.post("/article", response_model=dict)
def create_article(
    article: ArticleCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    new_article = KnowledgeArticle(
        title=article.title,
        content=article.content,
        summary=article.summary,
        category=article.category,
        tags=article.tags,
        article_type=article.article_type,
        product_id=article.product_id,
        author_id=current_user["id"],
        is_published=article.is_published,
        is_featured=article.is_featured
    )
    db.add(new_article)
    db.commit()
    db.refresh(new_article)

    logger.info(f"用户 {current_user.get('username')} 创建知识库文章: {article.title}")

    return {"code": 200, "message": "创建成功", "data": new_article.to_dict()}


@router.put("/article/{article_id}", response_model=dict)
def update_article(
    article_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    summary: Optional[str] = None,
    category: Optional[str] = None,
    tags: Optional[str] = None,
    article_type: Optional[str] = None,
    product_id: Optional[int] = None,
    is_published: Optional[int] = None,
    is_featured: Optional[int] = None,
    is_top: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    article = db.query(KnowledgeArticle).filter(KnowledgeArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")

    if article.author_id != current_user["id"] and current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="无权限修改")

    if title is not None:
        article.title = title
    if content is not None:
        article.content = content
    if summary is not None:
        article.summary = summary
    if category is not None:
        article.category = category
    if tags is not None:
        article.tags = tags
    if article_type is not None:
        article.article_type = article_type
    if product_id is not None:
        article.product_id = product_id
    if is_published is not None:
        article.is_published = is_published
    if is_featured is not None:
        article.is_featured = is_featured
    if is_top is not None:
        article.is_top = is_top

    db.commit()
    db.refresh(article)

    logger.info(f"用户 {current_user.get('username')} 更新知识库文章: {article.title}")

    return {"code": 200, "message": "更新成功", "data": article.to_dict()}


@router.delete("/article/{article_id}", response_model=dict)
def delete_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    article = db.query(KnowledgeArticle).filter(KnowledgeArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")

    if article.author_id != current_user["id"] and current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="无权限删除")

    db.query(KnowledgeComment).filter(KnowledgeComment.article_id == article_id).delete()
    db.delete(article)
    db.commit()

    logger.info(f"用户 {current_user.get('username')} 删除知识库文章: {article.title}")

    return {"code": 200, "message": "删除成功"}


@router.get("/categories", response_model=dict)
def get_categories(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    categories = db.query(KnowledgeArticle.category).filter(
        KnowledgeArticle.category != None,
        KnowledgeArticle.is_published == 1
    ).distinct().all()

    return {
        "code": 200,
        "message": "success",
        "data": [c[0] for c in categories if c[0]]
    }


@router.get("/featured", response_model=dict)
def get_featured_articles(
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    articles = db.query(KnowledgeArticle).filter(
        KnowledgeArticle.is_published == 1,
        KnowledgeArticle.is_featured == 1
    ).order_by(KnowledgeArticle.create_time.desc()).limit(limit).all()

    return {
        "code": 200,
        "message": "success",
        "data": [a.to_dict() for a in articles]
    }


@router.post("/article/{article_id}/like", response_model=dict)
def like_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    article = db.query(KnowledgeArticle).filter(KnowledgeArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")

    article.like_count = (article.like_count or 0) + 1
    db.commit()

    return {"code": 200, "message": "点赞成功", "data": {"like_count": article.like_count}}


@router.post("/comment", response_model=dict)
def create_comment(
    article_id: int,
    content: str,
    parent_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    article = db.query(KnowledgeArticle).filter(KnowledgeArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")

    comment = KnowledgeComment(
        article_id=article_id,
        content=content,
        user_id=current_user["id"],
        parent_id=parent_id
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)

    logger.info(f"用户 {current_user.get('username')} 评论文章: {article.title}")

    return {"code": 200, "message": "评论成功", "data": comment.to_dict()}


@router.delete("/comment/{comment_id}", response_model=dict)
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    comment = db.query(KnowledgeComment).filter(KnowledgeComment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")

    if comment.user_id != current_user["id"] and current_user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="无权限删除")

    db.delete(comment)
    db.commit()

    return {"code": 200, "message": "删除成功"}


from sqlalchemy import func
