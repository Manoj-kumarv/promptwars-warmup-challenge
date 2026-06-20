"""Meal plan & grocery Pydantic schemas."""
from datetime import date
from typing import Optional
import uuid

from pydantic import BaseModel, Field


# ── Grocery ───────────────────────────────────────────────────────────────────

class GroceryItemOut(BaseModel):
    id: str
    name: str
    quantity: Optional[str] = None
    unit: Optional[str] = None
    estimated_cost_usd: Optional[float] = None
    category: Optional[str] = None
    substitution: Optional[str] = None
    is_checked: bool = False

    model_config = {"from_attributes": True}

    def model_post_init(self, __context) -> None:  # type: ignore[override]
        # Coerce UUID to string for JSON serialisation
        if isinstance(self.id, uuid.UUID):
            object.__setattr__(self, "id", str(self.id))


# ── Meal Plan ─────────────────────────────────────────────────────────────────

class MealPlanCreate(BaseModel):
    plan_date: date
    breakfast: Optional[str] = Field(None, max_length=500)
    lunch: Optional[str] = Field(None, max_length=500)
    dinner: Optional[str] = Field(None, max_length=500)
    budget_usd: Optional[float] = Field(None, gt=0, le=10_000)


class MealPlanOut(BaseModel):
    id: str
    plan_date: date
    breakfast: Optional[str] = None
    lunch: Optional[str] = None
    dinner: Optional[str] = None
    budget_usd: Optional[float] = None
    grocery_items: list[GroceryItemOut] = []

    model_config = {"from_attributes": True}

    def model_post_init(self, __context) -> None:  # type: ignore[override]
        if isinstance(self.id, uuid.UUID):
            object.__setattr__(self, "id", str(self.id))


class BudgetFeasibilityOut(BaseModel):
    feasible: bool
    total_estimated_cost: float
    budget_usd: Optional[float]
    message: str
