"""Meal plan CRUD business logic."""
import logging
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.meal_plan import GroceryItem, MealPlan
from app.schemas.meal_plan import BudgetFeasibilityOut, GroceryItemOut, MealPlanCreate, MealPlanOut
from app.services.grocery_engine import (
    check_budget_feasibility,
    generate_grocery_list,
)

logger = logging.getLogger(__name__)


async def create_or_update_meal_plan(
    user_id: str,
    payload: MealPlanCreate,
    db: AsyncSession,
) -> MealPlanOut:
    # Upsert: one plan per user per date
    result = await db.execute(
        select(MealPlan)
        .where(MealPlan.user_id == user_id, MealPlan.plan_date == payload.plan_date)
        .options(selectinload(MealPlan.grocery_items))
    )
    plan: MealPlan | None = result.scalar_one_or_none()

    if plan:
        plan.breakfast = payload.breakfast
        plan.lunch = payload.lunch
        plan.dinner = payload.dinner
        plan.budget_usd = payload.budget_usd
        # Clear existing grocery items before regenerating
        for item in list(plan.grocery_items):
            await db.delete(item)
        await db.flush()
    else:
        plan = MealPlan(
            user_id=user_id,
            plan_date=payload.plan_date,
            breakfast=payload.breakfast,
            lunch=payload.lunch,
            dinner=payload.dinner,
            budget_usd=payload.budget_usd,
        )
        db.add(plan)
        await db.flush()

    # Generate grocery list from rule-based engine
    ingredients = generate_grocery_list(payload.breakfast, payload.lunch, payload.dinner)
    grocery_items = [
        GroceryItem(
            meal_plan_id=plan.id,
            name=ing.name,
            quantity=ing.quantity,
            unit=ing.unit,
            category=ing.category,
            estimated_cost_usd=ing.estimated_cost_usd,
            substitution=ing.substitution,
        )
        for ing in ingredients
    ]
    db.add_all(grocery_items)
    await db.flush()

    # Reload with relationships
    await db.refresh(plan)
    result2 = await db.execute(
        select(MealPlan)
        .where(MealPlan.id == plan.id)
        .options(selectinload(MealPlan.grocery_items))
    )
    plan = result2.scalar_one()

    logger.info("Meal plan saved for user %s on %s", user_id, payload.plan_date)
    return _to_out(plan)


async def get_meal_plan(
    user_id: str,
    plan_date: date,
    db: AsyncSession,
) -> MealPlanOut:
    result = await db.execute(
        select(MealPlan)
        .where(MealPlan.user_id == user_id, MealPlan.plan_date == plan_date)
        .options(selectinload(MealPlan.grocery_items))
    )
    plan: MealPlan | None = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No meal plan found for {plan_date}.",
        )
    return _to_out(plan)


async def get_grocery_list(
    user_id: str,
    plan_date: date,
    db: AsyncSession,
) -> list[GroceryItemOut]:
    result = await db.execute(
        select(MealPlan)
        .where(MealPlan.user_id == user_id, MealPlan.plan_date == plan_date)
        .options(selectinload(MealPlan.grocery_items))
    )
    plan: MealPlan | None = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No meal plan found for {plan_date}.",
        )
    return [
        GroceryItemOut(
            id=str(item.id),
            name=item.name,
            quantity=item.quantity,
            unit=item.unit,
            estimated_cost_usd=float(item.estimated_cost_usd) if item.estimated_cost_usd else None,
            category=item.category,
            substitution=item.substitution,
            is_checked=item.is_checked,
        )
        for item in plan.grocery_items
    ]


async def get_budget_feasibility(
    user_id: str,
    plan_date: date,
    db: AsyncSession,
) -> BudgetFeasibilityOut:
    items = await get_grocery_list(user_id, plan_date, db)
    result = await db.execute(
        select(MealPlan).where(
            MealPlan.user_id == user_id, MealPlan.plan_date == plan_date
        )
    )
    plan: MealPlan | None = result.scalar_one_or_none()
    budget = float(plan.budget_usd) if plan and plan.budget_usd else None

    from app.services.grocery_engine import IngredientInfo  # local import to avoid circular

    fake_items = [
        IngredientInfo(
            name=i.name,
            quantity=i.quantity or "",
            unit=i.unit or "",
            category=i.category or "",
            estimated_cost_usd=i.estimated_cost_usd or 0.0,
        )
        for i in items
    ]
    feasibility = check_budget_feasibility(fake_items, budget)
    return BudgetFeasibilityOut(**feasibility)


def _to_out(plan: MealPlan) -> MealPlanOut:
    return MealPlanOut(
        id=str(plan.id),
        plan_date=plan.plan_date,
        breakfast=plan.breakfast,
        lunch=plan.lunch,
        dinner=plan.dinner,
        budget_usd=float(plan.budget_usd) if plan.budget_usd else None,
        grocery_items=[
            GroceryItemOut(
                id=str(item.id),
                name=item.name,
                quantity=item.quantity,
                unit=item.unit,
                estimated_cost_usd=float(item.estimated_cost_usd) if item.estimated_cost_usd else None,
                category=item.category,
                substitution=item.substitution,
                is_checked=item.is_checked,
            )
            for item in plan.grocery_items
        ],
    )
