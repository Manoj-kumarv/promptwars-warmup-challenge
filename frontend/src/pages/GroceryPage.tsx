import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { getGroceryList } from "@/lib/api";
import type { GroceryItem } from "@/types";
import Alert from "@/components/Alert";
import Spinner from "@/components/Spinner";

const CATEGORY_ICONS: Record<string, string> = {
  produce: "🥦",
  dairy: "🥛",
  "dairy/eggs": "🥚",
  meat: "🥩",
  seafood: "🐟",
  grains: "🌾",
  pantry: "🏺",
  condiments: "🧴",
  sweeteners: "🍯",
};

function categoryIcon(cat: string | null): string {
  if (!cat) return "🛒";
  const key = cat.toLowerCase();
  return CATEGORY_ICONS[key] ?? "🛒";
}

export default function GroceryPage() {
  const [searchParams] = useSearchParams();
  const [planDate, setPlanDate] = useState(
    searchParams.get("date") ?? new Date().toISOString().split("T")[0]
  );

  const [items, setItems] = useState<GroceryItem[]>([]);
  const [checked, setChecked] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>("all");

  const loadList = useCallback(async () => {
    if (!planDate) return;
    setLoading(true);
    setError(null);
    try {
      const data = await getGroceryList(planDate);
      setItems(data);
      setChecked(new Set(data.filter((i) => i.is_checked).map((i) => i.id)));
    } catch (err: unknown) {
      if (err instanceof Error && err.message.includes("404")) {
        setItems([]);
      } else {
        setError(err instanceof Error ? err.message : "Failed to load grocery list.");
      }
    } finally {
      setLoading(false);
    }
  }, [planDate]);

  useEffect(() => {
    loadList();
  }, [loadList]);

  function toggleChecked(id: string) {
    setChecked((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  // Derive categories from items
  const categories = ["all", ...Array.from(new Set(items.map((i) => i.category ?? "other")))];

  const visibleItems =
    filter === "all"
      ? items
      : items.filter((i) => (i.category ?? "other") === filter);

  const totalCost = items.reduce((sum, i) => sum + (i.estimated_cost_usd ?? 0), 0);
  const checkedCost = items
    .filter((i) => checked.has(i.id))
    .reduce((sum, i) => sum + (i.estimated_cost_usd ?? 0), 0);

  return (
    <main className="grocery-page" aria-labelledby="grocery-heading">
      <div className="page-container">
        <div className="page-header">
          <h1 id="grocery-heading">🛒 Grocery List</h1>
          <div className="date-picker-wrap">
            <label htmlFor="grocery-date" className="sr-only">
              Select date
            </label>
            <input
              id="grocery-date"
              type="date"
              value={planDate}
              onChange={(e) => setPlanDate(e.target.value)}
              className="date-input"
              aria-label="Grocery list date"
            />
          </div>
        </div>

        {error && <Alert type="error" message={error} />}

        {loading ? (
          <Spinner label="Loading grocery list…" />
        ) : items.length === 0 ? (
          <div className="empty-state">
            <p>
              No grocery list yet for {planDate}.{" "}
              <a href={`/meal-plan?date=${planDate}`}>Plan your meals</a> to generate one automatically.
            </p>
          </div>
        ) : (
          <>
            {/* Summary bar */}
            <div className="grocery-summary" aria-label="Shopping summary">
              <span>
                {checked.size} / {items.length} items checked
              </span>
              <span className="cost-summary">
                ${checkedCost.toFixed(2)} / ${totalCost.toFixed(2)} estimated
              </span>
            </div>

            {/* Category filter */}
            <div
              className="category-filter"
              role="group"
              aria-label="Filter by category"
            >
              {categories.map((cat) => (
                <button
                  key={cat}
                  onClick={() => setFilter(cat)}
                  className={`filter-chip ${filter === cat ? "active" : ""}`}
                  aria-pressed={filter === cat}
                >
                  {cat === "all" ? "All" : `${categoryIcon(cat)} ${cat}`}
                </button>
              ))}
            </div>

            {/* Item list */}
            <ul className="grocery-list" role="list" aria-label="Grocery items">
              {visibleItems.map((item) => (
                <li
                  key={item.id}
                  className={`grocery-item ${checked.has(item.id) ? "checked" : ""}`}
                >
                  <label className="item-check-label">
                    <input
                      type="checkbox"
                      checked={checked.has(item.id)}
                      onChange={() => toggleChecked(item.id)}
                      aria-label={`Mark ${item.name} as ${checked.has(item.id) ? "unchecked" : "checked"}`}
                    />
                    <span className="item-check-box" aria-hidden="true" />
                  </label>

                  <div className="item-body">
                    <div className="item-top">
                      <span className="item-icon" aria-hidden="true">
                        {categoryIcon(item.category)}
                      </span>
                      <span className={`item-name ${checked.has(item.id) ? "struck" : ""}`}>
                        {item.name}
                      </span>
                      {item.quantity && (
                        <span className="item-qty" aria-label={`Quantity: ${item.quantity} ${item.unit ?? ""}`}>
                          {item.quantity} {item.unit}
                        </span>
                      )}
                      {item.estimated_cost_usd != null && (
                        <span className="item-cost" aria-label={`Estimated cost: $${item.estimated_cost_usd.toFixed(2)}`}>
                          ~${item.estimated_cost_usd.toFixed(2)}
                        </span>
                      )}
                    </div>

                    {item.substitution && (
                      <p className="item-substitution" aria-label={`Substitution: ${item.substitution}`}>
                        💡 <em>Sub:</em> {item.substitution}
                      </p>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          </>
        )}
      </div>
    </main>
  );
}
