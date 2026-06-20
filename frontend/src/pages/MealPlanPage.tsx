import { FormEvent, useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  createMealPlan,
  getBudgetFeasibility,
  getMealPlan,
} from "@/lib/api";
import type { BudgetFeasibility, MealPlan } from "@/types";
import Alert from "@/components/Alert";
import Spinner from "@/components/Spinner";

const MEAL_SUGGESTIONS = {
  breakfast: ["Oatmeal", "Eggs and toast", "Pancakes", "Smoothie", "Yogurt with granola", "Cereal"],
  lunch: ["Sandwich", "Salad", "Soup", "Pasta", "Rice bowl", "Wrap"],
  dinner: [
    "Chicken with grilled vegetables",
    "Stir fry with tofu",
    "Fish fillet",
    "Tacos",
    "Curry",
    "Burger",
    "Pizza",
    "Steak",
  ],
};

export default function MealPlanPage() {
  const [searchParams] = useSearchParams();
  const [planDate, setPlanDate] = useState(
    searchParams.get("date") ?? new Date().toISOString().split("T")[0]
  );
  const [activeTab, setActiveTab] = useState<"plan" | "budget">(
    (searchParams.get("tab") as "plan" | "budget") ?? "plan"
  );

  const [breakfast, setBreakfast] = useState("");
  const [lunch, setLunch] = useState("");
  const [dinner, setDinner] = useState("");
  const [budget, setBudget] = useState("");

  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const [plan, setPlan] = useState<MealPlan | null>(null);
  const [feasibility, setFeasibility] = useState<BudgetFeasibility | null>(null);

  const loadPlan = useCallback(async () => {
    if (!planDate) return;
    setLoading(true);
    setError(null);
    try {
      const data = await getMealPlan(planDate);
      setPlan(data);
      setBreakfast(data.breakfast ?? "");
      setLunch(data.lunch ?? "");
      setDinner(data.dinner ?? "");
      setBudget(data.budget_usd != null ? String(data.budget_usd) : "");
    } catch (err: unknown) {
      // 404 means no plan yet — that's fine
      if (err instanceof Error && err.message.includes("404")) {
        setPlan(null);
        setBreakfast("");
        setLunch("");
        setDinner("");
        setBudget("");
      } else {
        setError(err instanceof Error ? err.message : "Failed to load plan.");
      }
    } finally {
      setLoading(false);
    }
  }, [planDate]);

  useEffect(() => {
    loadPlan();
  }, [loadPlan]);

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setSaving(true);
    try {
      const saved = await createMealPlan({
        plan_date: planDate,
        breakfast: breakfast || undefined,
        lunch: lunch || undefined,
        dinner: dinner || undefined,
        budget_usd: budget ? parseFloat(budget) : undefined,
      });
      setPlan(saved);
      setSuccess("Meal plan saved! Your grocery list has been updated.");
      setFeasibility(null); // reset so user refreshes
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to save plan.");
    } finally {
      setSaving(false);
    }
  }

  async function loadBudget() {
    if (!planDate) return;
    setError(null);
    setLoading(true);
    try {
      const f = await getBudgetFeasibility(planDate);
      setFeasibility(f);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load budget info.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="meal-plan-page" aria-labelledby="mp-heading">
      <div className="page-container">
        <div className="page-header">
          <h1 id="mp-heading">Meal Planner</h1>
          <div className="date-picker-wrap">
            <label htmlFor="plan-date" className="sr-only">
              Select date
            </label>
            <input
              id="plan-date"
              type="date"
              value={planDate}
              onChange={(e) => setPlanDate(e.target.value)}
              className="date-input"
              aria-label="Plan date"
            />
          </div>
        </div>

        {/* Tab navigation */}
        <div className="tabs" role="tablist" aria-label="Meal plan sections">
          <button
            role="tab"
            aria-selected={activeTab === "plan"}
            aria-controls="tab-plan"
            id="tab-btn-plan"
            onClick={() => setActiveTab("plan")}
            className={`tab-btn ${activeTab === "plan" ? "active" : ""}`}
          >
            🍽️ Meal Plan
          </button>
          <button
            role="tab"
            aria-selected={activeTab === "budget"}
            aria-controls="tab-budget"
            id="tab-btn-budget"
            onClick={() => {
              setActiveTab("budget");
              if (!feasibility) loadBudget();
            }}
            className={`tab-btn ${activeTab === "budget" ? "active" : ""}`}
          >
            💰 Budget
          </button>
        </div>

        {error && <Alert type="error" message={error} />}
        {success && <Alert type="success" message={success} />}

        {/* Plan Tab */}
        <div
          id="tab-plan"
          role="tabpanel"
          aria-labelledby="tab-btn-plan"
          hidden={activeTab !== "plan"}
        >
          {loading ? (
            <Spinner label="Loading meal plan…" />
          ) : (
            <form onSubmit={handleSave} className="meal-form">
              <MealField
                id="breakfast"
                label="🌅 Breakfast"
                value={breakfast}
                onChange={setBreakfast}
                suggestions={MEAL_SUGGESTIONS.breakfast}
                placeholder="e.g. Oatmeal with honey"
              />
              <MealField
                id="lunch"
                label="☀️ Lunch"
                value={lunch}
                onChange={setLunch}
                suggestions={MEAL_SUGGESTIONS.lunch}
                placeholder="e.g. Grilled chicken salad"
              />
              <MealField
                id="dinner"
                label="🌙 Dinner"
                value={dinner}
                onChange={setDinner}
                suggestions={MEAL_SUGGESTIONS.dinner}
                placeholder="e.g. Pasta with marinara"
              />

              <div className="form-group budget-field">
                <label htmlFor="budget-input">
                  💵 Daily Budget (USD) <span className="hint">optional</span>
                </label>
                <input
                  id="budget-input"
                  type="number"
                  min="1"
                  max="10000"
                  step="0.01"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                  placeholder="e.g. 25.00"
                  aria-describedby="budget-desc"
                />
                <span id="budget-desc" className="field-hint">
                  We'll let you know if your meals fit within this amount.
                </span>
              </div>

              <div className="form-actions">
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={saving}
                  aria-busy={saving}
                >
                  {saving ? "Saving…" : "Save & Generate Grocery List"}
                </button>
              </div>
            </form>
          )}

          {plan && plan.grocery_items.length > 0 && (
            <div className="inline-grocery" aria-label="Grocery list preview">
              <h2>📋 Grocery List Preview</h2>
              <p className="list-count">
                {plan.grocery_items.length} items generated automatically
              </p>
              <ul className="grocery-preview-list" role="list">
                {plan.grocery_items.slice(0, 6).map((item) => (
                  <li key={item.id} className="grocery-preview-item">
                    <span className="item-name">{item.name}</span>
                    {item.quantity && (
                      <span className="item-qty">
                        {item.quantity} {item.unit}
                      </span>
                    )}
                    {item.estimated_cost_usd != null && (
                      <span className="item-cost">
                        ~${item.estimated_cost_usd.toFixed(2)}
                      </span>
                    )}
                  </li>
                ))}
                {plan.grocery_items.length > 6 && (
                  <li className="more-items">
                    + {plan.grocery_items.length - 6} more items →{" "}
                    <a href={`/grocery?date=${planDate}`}>View all</a>
                  </li>
                )}
              </ul>
            </div>
          )}
        </div>

        {/* Budget Tab */}
        <div
          id="tab-budget"
          role="tabpanel"
          aria-labelledby="tab-btn-budget"
          hidden={activeTab !== "budget"}
        >
          {loading ? (
            <Spinner label="Loading budget info…" />
          ) : feasibility ? (
            <BudgetCard feasibility={feasibility} />
          ) : (
            <div className="empty-state">
              <p>
                {plan
                  ? "Click the button below to check if your plan fits your budget."
                  : "Save a meal plan first, then check your budget here."}
              </p>
              {plan && (
                <button
                  className="btn btn-primary"
                  onClick={loadBudget}
                  aria-label="Check budget feasibility"
                >
                  Check Budget
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}

// ── Sub-components ────────────────────────────────────────────────────────────

interface MealFieldProps {
  id: string;
  label: string;
  value: string;
  onChange: (v: string) => void;
  suggestions: string[];
  placeholder: string;
}

function MealField({
  id,
  label,
  value,
  onChange,
  suggestions,
  placeholder,
}: MealFieldProps) {
  return (
    <div className="form-group meal-field">
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        type="text"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        list={`${id}-suggestions`}
        autoComplete="off"
        aria-describedby={`${id}-hint`}
      />
      <datalist id={`${id}-suggestions`}>
        {suggestions.map((s) => (
          <option key={s} value={s} />
        ))}
      </datalist>
      <span id={`${id}-hint`} className="field-hint">
        Type freely or pick a suggestion. Your grocery list updates automatically.
      </span>
    </div>
  );
}

function BudgetCard({ feasibility }: { feasibility: BudgetFeasibility }) {
  return (
    <div
      className={`budget-card ${feasibility.feasible ? "feasible" : "over-budget"}`}
      aria-label={`Budget status: ${feasibility.feasible ? "feasible" : "over budget"}`}
    >
      <div className="budget-status-icon" aria-hidden="true">
        {feasibility.feasible ? "✅" : "⚠️"}
      </div>
      <h2 className="budget-status-title">
        {feasibility.feasible ? "Budget Feasible!" : "Over Budget"}
      </h2>
      <p className="budget-message">{feasibility.message}</p>
      <div className="budget-breakdown">
        <div className="budget-row">
          <span>Estimated grocery cost</span>
          <strong>${feasibility.total_estimated_cost.toFixed(2)}</strong>
        </div>
        {feasibility.budget_usd != null && (
          <div className="budget-row">
            <span>Your budget</span>
            <strong>${feasibility.budget_usd.toFixed(2)}</strong>
          </div>
        )}
        {feasibility.budget_usd != null && (
          <div className={`budget-row total-row ${feasibility.feasible ? "" : "over"}`}>
            <span>{feasibility.feasible ? "Remaining" : "Over by"}</span>
            <strong>
              ${Math.abs(
                feasibility.budget_usd - feasibility.total_estimated_cost
              ).toFixed(2)}
            </strong>
          </div>
        )}
      </div>
      {!feasibility.feasible && (
        <p className="budget-tip">
          💡 Tip: Check the grocery list for suggested substitutions to reduce costs.
        </p>
      )}
    </div>
  );
}
