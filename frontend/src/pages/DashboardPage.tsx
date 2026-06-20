import { Link } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";

export default function DashboardPage() {
  const { user } = useAuth();
  const today = new Date().toISOString().split("T")[0];

  return (
    <main className="dashboard-page" aria-labelledby="dash-heading">
      <div className="page-container">
        <section className="dashboard-hero">
          <h1 id="dash-heading">
            Good{getTimeOfDay()}, {user?.full_name ?? user?.email?.split("@")[0]} 👋
          </h1>
          <p className="hero-subtitle">
            What's on the menu today? Let's plan your meals and build your shopping list.
          </p>
        </section>

        <section className="card-grid" aria-label="Quick actions">
          <article className="card">
            <div className="card-icon" aria-hidden="true">🥗</div>
            <h2>Plan Today's Meals</h2>
            <p>Set your breakfast, lunch, and dinner to automatically generate a grocery list.</p>
            <Link
              to={`/meal-plan?date=${today}`}
              className="btn btn-primary"
              aria-label="Plan meals for today"
            >
              Plan meals →
            </Link>
          </article>

          <article className="card">
            <div className="card-icon" aria-hidden="true">🛒</div>
            <h2>Grocery List</h2>
            <p>View your auto-generated grocery list with cost estimates and ingredient substitutions.</p>
            <Link
              to={`/grocery?date=${today}`}
              className="btn btn-secondary"
              aria-label="View today's grocery list"
            >
              View list →
            </Link>
          </article>

          <article className="card">
            <div className="card-icon" aria-hidden="true">💰</div>
            <h2>Budget Tracker</h2>
            <p>Check if your meal plan fits your daily food budget before you shop.</p>
            <Link
              to={`/meal-plan?date=${today}&tab=budget`}
              className="btn btn-secondary"
              aria-label="Check budget for today"
            >
              Check budget →
            </Link>
          </article>
        </section>

        <section className="how-it-works">
          <h2>How it works</h2>
          <ol className="steps-list">
            <li>
              <strong>Plan</strong> — Enter your breakfast, lunch, and dinner ideas
            </li>
            <li>
              <strong>Auto-generate</strong> — We build your grocery list instantly
            </li>
            <li>
              <strong>Budget check</strong> — See if your plan fits your wallet
            </li>
            <li>
              <strong>Substitutions</strong> — Swap expensive ingredients for budget-friendly alternatives
            </li>
          </ol>
        </section>
      </div>
    </main>
  );
}

function getTimeOfDay(): string {
  const hour = new Date().getHours();
  if (hour < 12) return "morning";
  if (hour < 17) return "afternoon";
  return "evening";
}
