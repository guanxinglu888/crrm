from sqlalchemy import Column, BigInteger, String, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import BaseMixin


class KnowledgeArticle(BaseMixin, Base):
    __tablename__ = "knowledge_article"

    title = Column(String(300), nullable=False, comment="文章标题")
    content = Column(Text, comment="文章内容(支持富文本)")
    summary = Column(String(500), comment="文章摘要")
    category = Column(String(100), comment="分类")
    tags = Column(String(500), comment="标签")
    article_type = Column(String(50), default="article", comment="类型 article/product_faq/sales_tips/case_study")

    product_id = Column(BigInteger, ForeignKey("product.id"), comment="关联产品")
    author_id = Column(BigInteger, ForeignKey("user.id"), comment="作者")

    view_count = Column(Integer, default=0, comment="浏览次数")
    like_count = Column(Integer, default=0, comment="点赞次数")
    is_published = Column(Integer, default=1, comment="是否发布 0-草稿 1-已发布")
    is_top = Column(Integer, default=0, comment="是否置顶")
    is_featured = Column(Integer, default=0, comment="是否推荐")

    related_articles = Column(String(500), comment="相关文章ID列表")

    author = relationship("User", foreign_keys=[author_id])

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'author') and self.author:
            result['author_name'] = self.author.real_name or self.author.username
        return result


class KnowledgeComment(BaseMixin, Base):
    __tablename__ = "knowledge_comment"

    article_id = Column(BigInteger, ForeignKey("knowledge_article.id"), nullable=False, index=True, comment="文章ID")
    content = Column(Text, nullable=False, comment="评论内容")
    user_id = Column(BigInteger, ForeignKey("user.id"), comment="评论用户")
    parent_id = Column(BigInteger, ForeignKey("knowledge_comment.id"), comment="父评论ID")
    like_count = Column(Integer, default=0, comment="点赞数")

    article = relationship("KnowledgeArticle", foreign_keys=[article_id])
    user = relationship("User", foreign_keys=[user_id])
    parent = relationship("KnowledgeComment", remote_side="KnowledgeComment.id", foreign_keys=[parent_id])

    def to_dict(self):
        result = {c.name: getattr(self, c.name) for c in self.__table__.columns}
        if hasattr(self, 'user') and self.user:
            result['user_name'] = self.user.real_name or self.user.username
        return result
