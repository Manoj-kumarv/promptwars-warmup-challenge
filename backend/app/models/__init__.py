# models package — import all models so SQLAlchemy mapper picks them up
from app.models.user import User  # noqa: F401
from app.models.meal_plan import MealPlan, GroceryItem  # noqa: F401
