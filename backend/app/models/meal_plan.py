"""SQLAlchemy ORM models — meal_plans and grocery_items tables."""
import uuid
from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    plan_date: Mapped[date] = mapped_column(Date, nullable=False)
    breakfast: Mapped[str] = mapped_column(Text, nullable=True)
    lunch: Mapped[str] = mapped_column(Text, nullable=True)
    dinner: Mapped[str] = mapped_column(Text, nullable=True)
    budget_usd: Mapped[float] = mapped_column(Numeric(10, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user: Mapped["User"] = relationship("User", back_populates="meal_plans")  # noqa: F821
    grocery_items: Mapped[list["GroceryItem"]] = relationship(
        "GroceryItem", back_populates="meal_plan", cascade="all, delete-orphan"
    )


class GroceryItem(Base):
    __tablename__ = "grocery_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    meal_plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("meal_plans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    quantity: Mapped[str] = mapped_column(String(100), nullable=True)
    unit: Mapped[str] = mapped_column(String(50), nullable=True)
    estimated_cost_usd: Mapped[float] = mapped_column(Numeric(8, 2), nullable=True)
    category: Mapped[str] = mapped_column(String(100), nullable=True)  # produce, dairy, etc.
    substitution: Mapped[str] = mapped_column(String(300), nullable=True)
    is_checked: Mapped[bool] = mapped_column(default=False)

    meal_plan: Mapped["MealPlan"] = relationship("MealPlan", back_populates="grocery_items")
