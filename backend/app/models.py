from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), default="user", nullable=False)
    club = Column(String(50), default="FC Barcelona", nullable=False)
    manager_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    manager = relationship("User", remote_side=[id], back_populates="underworking_coaches")
    underworking_coaches = relationship("User", back_populates="manager")
    tactics = relationship("Tactic", back_populates="owner", cascade="all, delete-orphan")


class Tactic(Base):
    __tablename__ = "tactics"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    opponent = Column(String(200), nullable=False)
    formation = Column(String(50), nullable=False)
    notes = Column(Text, nullable=True)
    secret_lineup = Column(Text, nullable=True)
    opponent_lineup_analysis = Column(Text, nullable=True)
    status = Column(String(50), default="DRAFT", nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    owner = relationship("User", back_populates="tactics")
