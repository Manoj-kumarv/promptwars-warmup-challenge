export interface User {
  id: string;
  email: string;
  full_name: string | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface GroceryItem {
  id: string;
  name: string;
  quantity: string | null;
  unit: string | null;
  estimated_cost_usd: number | null;
  category: string | null;
  substitution: string | null;
  is_checked: boolean;
}

export interface MealPlan {
  id: string;
  plan_date: string; // ISO date string
  breakfast: string | null;
  lunch: string | null;
  dinner: string | null;
  budget_usd: number | null;
  grocery_items: GroceryItem[];
}

export interface MealPlanCreate {
  plan_date: string;
  breakfast?: string;
  lunch?: string;
  dinner?: string;
  budget_usd?: number;
}

export interface BudgetFeasibility {
  feasible: boolean;
  total_estimated_cost: number;
  budget_usd: number | null;
  message: string;
}

export interface ApiError {
  detail: string;
}
