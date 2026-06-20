"""Meal plan endpoints."""
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.dependencies import get_current_user_id
from app.schemas.meal_plan import BudgetFeasibilityOut, GroceryItemOut, MealPlanCreate, MealPlanOut
from app.services import meal_plan_service

router = APIRouter(prefix="/meal-plan", tags=["meal-plan"])


@router.post(
    "",
    response_model=MealPlanOut,
    status_code=201,
    summary="Create or update today's meal plan and auto-generate grocery list",
)
async def create_meal_plan(
    payload: MealPlanCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await meal_plan_service.create_or_update_meal_plan(user_id, payload, db)


@router.get(
    "",
    response_model=MealPlanOut,
    summary="Get meal plan for a specific date",
)
async def get_meal_plan(
    plan_date: date = Query(..., description="ISO date, e.g. 2024-07-04"),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await meal_plan_service.get_meal_plan(user_id, plan_date, db)


@router.get(
    "/grocery-list",
    response_model=list[GroceryItemOut],
    summary="Get grocery list for a specific meal plan date",
)
async def get_grocery_list(
    plan_date: date = Query(..., description="ISO date, e.g. 2024-07-04"),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await meal_plan_service.get_grocery_list(user_id, plan_date, db)


@router.get(
    "/budget",
    response_model=BudgetFeasibilityOut,
    summary="Check if the meal plan fits within the budget",
)
async def budget_check(
    plan_date: date = Query(..., description="ISO date, e.g. 2024-07-04"),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    return await meal_plan_service.get_budget_feasibility(user_id, plan_date, db)
