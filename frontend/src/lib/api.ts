/**
 * API abstraction layer.
 * All requests flow through here so auth headers and base URL are centralised.
 */
import type {
  BudgetFeasibility,
  GroceryItem,
  MealPlan,
  MealPlanCreate,
  TokenResponse,
  User,
} from "@/types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

class ApiError extends Error {
  constructor(
    public status: number,
    message: string
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const token = localStorage.getItem("access_token");
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const res = await fetch(`${BASE_URL}${path}`, { ...options, headers });

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // non-JSON error body — use default
    }
    throw new ApiError(res.status, detail);
  }

  // 204 No Content
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

// ── Auth ─────────────────────────────────────────────────────────────────────

export async function signup(
  email: string,
  password: string,
  full_name?: string
): Promise<TokenResponse> {
  return request<TokenResponse>("/auth/signup", {
    method: "POST",
    body: JSON.stringify({ email, password, full_name }),
  });
}

export async function login(
  email: string,
  password: string
): Promise<TokenResponse> {
  return request<TokenResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export async function getMe(): Promise<User> {
  return request<User>("/auth/me");
}

// ── Meal Plan ─────────────────────────────────────────────────────────────────

export async function createMealPlan(data: MealPlanCreate): Promise<MealPlan> {
  return request<MealPlan>("/meal-plan", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function getMealPlan(planDate: string): Promise<MealPlan> {
  return request<MealPlan>(`/meal-plan?plan_date=${planDate}`);
}

export async function getGroceryList(planDate: string): Promise<GroceryItem[]> {
  return request<GroceryItem[]>(`/meal-plan/grocery-list?plan_date=${planDate}`);
}

export async function getBudgetFeasibility(
  planDate: string
): Promise<BudgetFeasibility> {
  return request<BudgetFeasibility>(`/meal-plan/budget?plan_date=${planDate}`);
}

export { ApiError };
