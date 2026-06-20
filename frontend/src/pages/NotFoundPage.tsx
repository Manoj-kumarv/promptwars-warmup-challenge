import { Link } from "react-router-dom";

export default function NotFoundPage() {
  return (
    <main className="not-found-page" aria-labelledby="nf-heading">
      <div className="page-container center">
        <span className="nf-emoji" aria-hidden="true">🍳</span>
        <h1 id="nf-heading">404 — Page not found</h1>
        <p>Looks like this recipe doesn't exist.</p>
        <Link to="/" className="btn btn-primary">
          Back to home
        </Link>
      </div>
    </main>
  );
}
