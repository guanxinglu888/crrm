from sqlalchemy.orm import Session
from app.models import User
from app.core.security import get_password_hash, verify_password


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    return user


def create_user(db: Session, username: str, password: str, real_name: str, role: str = "sales") -> User:
    user = User(
        username=username,
        password=get_password_hash(password),
        real_name=real_name,
        role=role,
        status=1
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
