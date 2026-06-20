"""
Rule-based grocery list generation engine.
No AI/LLM — purely deterministic keyword matching and lookup tables.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class IngredientInfo:
    name: str
    quantity: str
    unit: str
    category: str
    estimated_cost_usd: float
    substitution: Optional[str] = None


# ---------------------------------------------------------------------------
# Ingredient knowledge base
# Keys are lowercase meal keywords; values are lists of required ingredients
# ---------------------------------------------------------------------------
_INGREDIENT_DB: dict[str, list[IngredientInfo]] = {
    # ── Breakfast ───────────────────────────────────────────────────────────
    "oatmeal": [
        IngredientInfo("Rolled oats", "1", "cup", "grains", 0.30, "Quick oats"),
        IngredientInfo("Milk", "1", "cup", "dairy", 0.25, "Oat milk or almond milk"),
        IngredientInfo("Honey", "1", "tbsp", "sweeteners", 0.10, "Maple syrup or sugar"),
    ],
    "eggs": [
        IngredientInfo("Eggs", "2", "large", "dairy/eggs", 0.50, "Tofu scramble"),
        IngredientInfo("Butter", "1", "tsp", "dairy", 0.05, "Olive oil or margarine"),
    ],
    "pancakes": [
        IngredientInfo("All-purpose flour", "1", "cup", "grains", 0.20),
        IngredientInfo("Eggs", "1", "large", "dairy/eggs", 0.25, "Flax egg (1 tbsp flaxseed + 3 tbsp water)"),
        IngredientInfo("Milk", "3/4", "cup", "dairy", 0.20, "Any plant-based milk"),
        IngredientInfo("Baking powder", "1", "tsp", "pantry", 0.02),
        IngredientInfo("Sugar", "1", "tbsp", "sweeteners", 0.03),
        IngredientInfo("Butter", "2", "tbsp", "dairy", 0.10, "Vegetable oil"),
    ],
    "toast": [
        IngredientInfo("Bread", "2", "slices", "grains", 0.30, "English muffin or bagel"),
        IngredientInfo("Butter", "1", "tbsp", "dairy", 0.05, "Margarine or avocado"),
    ],
    "yogurt": [
        IngredientInfo("Greek yogurt", "1", "cup", "dairy", 0.80, "Regular yogurt or coconut yogurt"),
        IngredientInfo("Granola", "1/4", "cup", "grains", 0.25, "Muesli or chopped nuts"),
    ],
    "smoothie": [
        IngredientInfo("Banana", "1", "medium", "produce", 0.20, "Frozen mango or peach"),
        IngredientInfo("Milk", "1", "cup", "dairy", 0.25, "Any plant-based milk"),
        IngredientInfo("Spinach", "1", "handful", "produce", 0.30, "Kale or romaine"),
    ],
    "cereal": [
        IngredientInfo("Cereal", "1", "cup", "grains", 0.40, "Oatmeal or granola"),
        IngredientInfo("Milk", "1", "cup", "dairy", 0.25, "Any plant-based milk"),
    ],
    # ── Lunch ───────────────────────────────────────────────────────────────
    "sandwich": [
        IngredientInfo("Bread", "2", "slices", "grains", 0.30, "Wrap or pita"),
        IngredientInfo("Deli turkey", "3", "oz", "meat", 1.20, "Canned tuna or chickpeas"),
        IngredientInfo("Lettuce", "2", "leaves", "produce", 0.15),
        IngredientInfo("Tomato", "2", "slices", "produce", 0.20),
        IngredientInfo("Mustard", "1", "tsp", "condiments", 0.05, "Mayo or hummus"),
    ],
    "salad": [
        IngredientInfo("Mixed greens", "2", "cups", "produce", 0.50, "Romaine or spinach"),
        IngredientInfo("Cherry tomatoes", "1/2", "cup", "produce", 0.40),
        IngredientInfo("Cucumber", "1/2", "medium", "produce", 0.25),
        IngredientInfo("Olive oil", "1", "tbsp", "pantry", 0.15),
        IngredientInfo("Lemon juice", "1", "tbsp", "produce", 0.10, "Apple cider vinegar"),
    ],
    "soup": [
        IngredientInfo("Broth (chicken or vegetable)", "2", "cups", "pantry", 0.50, "Water + bouillon cube"),
        IngredientInfo("Onion", "1", "medium", "produce", 0.30),
        IngredientInfo("Carrot", "2", "medium", "produce", 0.30),
        IngredientInfo("Celery", "2", "stalks", "produce", 0.20),
        IngredientInfo("Garlic", "2", "cloves", "produce", 0.10),
    ],
    "pasta": [
        IngredientInfo("Pasta", "2", "oz", "grains", 0.30, "Rice or zucchini noodles"),
        IngredientInfo("Marinara sauce", "1/2", "cup", "pantry", 0.40, "Pesto or alfredo"),
        IngredientInfo("Parmesan cheese", "2", "tbsp", "dairy", 0.30, "Nutritional yeast"),
    ],
    "wrap": [
        IngredientInfo("Flour tortilla", "1", "large", "grains", 0.25, "Whole wheat tortilla or lettuce wrap"),
        IngredientInfo("Grilled chicken", "3", "oz", "meat", 1.50, "Canned chickpeas or black beans"),
        IngredientInfo("Shredded cheese", "2", "tbsp", "dairy", 0.25, "Vegan cheese or avocado"),
        IngredientInfo("Salsa", "2", "tbsp", "condiments", 0.15),
    ],
    "rice bowl": [
        IngredientInfo("Rice", "1/2", "cup (dry)", "grains", 0.20, "Quinoa or cauliflower rice"),
        IngredientInfo("Broccoli", "1", "cup", "produce", 0.40),
        IngredientInfo("Soy sauce", "1", "tbsp", "condiments", 0.05, "Coconut aminos or tamari"),
        IngredientInfo("Sesame oil", "1", "tsp", "pantry", 0.10),
    ],
    # ── Dinner ──────────────────────────────────────────────────────────────
    "chicken": [
        IngredientInfo("Chicken breast", "6", "oz", "meat", 3.00, "Tofu or tempeh"),
        IngredientInfo("Olive oil", "1", "tbsp", "pantry", 0.15),
        IngredientInfo("Garlic", "3", "cloves", "produce", 0.15),
        IngredientInfo("Lemon", "1", "medium", "produce", 0.40, "Lime or orange"),
    ],
    "steak": [
        IngredientInfo("Beef steak", "6", "oz", "meat", 6.00, "Portobello mushroom cap"),
        IngredientInfo("Butter", "1", "tbsp", "dairy", 0.05, "Olive oil"),
        IngredientInfo("Rosemary", "1", "sprig", "produce", 0.10, "Thyme or oregano"),
    ],
    "fish": [
        IngredientInfo("Salmon fillet", "6", "oz", "seafood", 4.00, "Tilapia or canned tuna"),
        IngredientInfo("Lemon", "1", "medium", "produce", 0.40),
        IngredientInfo("Dill", "1", "tsp", "produce", 0.10, "Parsley or thyme"),
    ],
    "stir fry": [
        IngredientInfo("Mixed vegetables (frozen)", "2", "cups", "produce", 1.00, "Fresh seasonal vegetables"),
        IngredientInfo("Soy sauce", "2", "tbsp", "condiments", 0.10),
        IngredientInfo("Sesame oil", "1", "tsp", "pantry", 0.10),
        IngredientInfo("Ginger", "1", "tsp", "produce", 0.10, "Ground ginger"),
        IngredientInfo("Tofu", "4", "oz", "meat", 0.80, "Chicken or shrimp"),
    ],
    "pizza": [
        IngredientInfo("Pizza dough", "1", "ball (16 oz)", "grains", 1.50, "Naan or pita bread"),
        IngredientInfo("Tomato sauce", "1/3", "cup", "pantry", 0.30),
        IngredientInfo("Mozzarella cheese", "1/2", "cup shredded", "dairy", 0.80, "Vegan mozzarella"),
        IngredientInfo("Bell pepper", "1/2", "medium", "produce", 0.40),
    ],
    "tacos": [
        IngredientInfo("Corn tortillas", "4", "small", "grains", 0.40, "Flour tortillas or lettuce cups"),
        IngredientInfo("Ground beef", "4", "oz", "meat", 2.00, "Ground turkey or black beans"),
        IngredientInfo("Taco seasoning", "1", "tbsp", "pantry", 0.15),
        IngredientInfo("Shredded lettuce", "1/2", "cup", "produce", 0.15),
        IngredientInfo("Sour cream", "2", "tbsp", "dairy", 0.20, "Greek yogurt or guacamole"),
    ],
    "curry": [
        IngredientInfo("Coconut milk", "1", "can (13.5 oz)", "pantry", 1.20, "Heavy cream or yogurt"),
        IngredientInfo("Onion", "1", "medium", "produce", 0.30),
        IngredientInfo("Tomato", "1", "large", "produce", 0.40),
        IngredientInfo("Curry powder", "2", "tsp", "pantry", 0.10),
        IngredientInfo("Chickpeas", "1", "can (15 oz)", "pantry", 0.80, "Chicken or lentils"),
        IngredientInfo("Rice", "1/2", "cup (dry)", "grains", 0.20),
    ],
    "burger": [
        IngredientInfo("Ground beef patty", "6", "oz", "meat", 2.50, "Black bean patty or turkey burger"),
        IngredientInfo("Burger bun", "1", "bun", "grains", 0.40, "Lettuce wrap or whole wheat bun"),
        IngredientInfo("Lettuce", "1", "leaf", "produce", 0.10),
        IngredientInfo("Tomato", "1", "slice", "produce", 0.15),
        IngredientInfo("Onion", "1", "slice", "produce", 0.05),
    ],
    "grilled vegetables": [
        IngredientInfo("Zucchini", "1", "medium", "produce", 0.60),
        IngredientInfo("Bell pepper", "1", "medium", "produce", 0.80),
        IngredientInfo("Eggplant", "1/2", "medium", "produce", 0.50),
        IngredientInfo("Olive oil", "2", "tbsp", "pantry", 0.30),
        IngredientInfo("Balsamic vinegar", "1", "tbsp", "pantry", 0.15, "Red wine vinegar"),
    ],
}

# Fallback — generic "unknown meal" staples
_GENERIC_INGREDIENTS: list[IngredientInfo] = [
    IngredientInfo("Salt", "to taste", "", "pantry", 0.01),
    IngredientInfo("Black pepper", "to taste", "", "pantry", 0.02),
    IngredientInfo("Olive oil", "1", "tbsp", "pantry", 0.15),
]


def _lookup(meal_text: str) -> list[IngredientInfo]:
    """Match meal description against known keywords and return ingredients."""
    text = (meal_text or "").lower()
    found: dict[str, IngredientInfo] = {}  # de-duplicate by ingredient name

    for keyword, items in _INGREDIENT_DB.items():
        if keyword in text:
            for item in items:
                found.setdefault(item.name, item)

    if not found:
        for item in _GENERIC_INGREDIENTS:
            found[item.name] = item

    return list(found.values())


def generate_grocery_list(
    breakfast: str | None,
    lunch: str | None,
    dinner: str | None,
) -> list[IngredientInfo]:
    """Return a de-duplicated grocery list for the day's meals."""
    combined: dict[str, IngredientInfo] = {}
    for meal in (breakfast, lunch, dinner):
        if meal:
            for item in _lookup(meal):
                combined.setdefault(item.name, item)
    return list(combined.values())


def check_budget_feasibility(
    items: list[IngredientInfo],
    budget_usd: float | None,
) -> dict:
    total = round(sum(i.estimated_cost_usd for i in items), 2)
    if budget_usd is None:
        return {
            "feasible": True,
            "total_estimated_cost": total,
            "budget_usd": None,
            "message": f"Estimated grocery cost: ${total:.2f}. No budget set.",
        }

    feasible = total <= budget_usd
    if feasible:
        message = (
            f"Budget is feasible. Estimated cost ${total:.2f} fits within your ${budget_usd:.2f} budget "
            f"(${budget_usd - total:.2f} remaining)."
        )
    else:
        over = total - budget_usd
        message = (
            f"Over budget by ${over:.2f}. Estimated ${total:.2f} exceeds your ${budget_usd:.2f} budget. "
            "Consider using suggested substitutions for cheaper alternatives."
        )
    return {
        "feasible": feasible,
        "total_estimated_cost": total,
        "budget_usd": budget_usd,
        "message": message,
    }
