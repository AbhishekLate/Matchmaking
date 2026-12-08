import { Link } from "react-router-dom";

export function LandingPage() {
  return (
    <section className="hero">
      <div className="hero-card">
        <p className="eyebrow">Curated matrimony for graduates</p>
        <h1>Find a life partner in a verified, educated community</h1>
        <p className="lead">
          Built for mentor-guided networks like Baba&apos;s bureau: degree verification,
          coordinator introductions, and privacy-first profiles.
        </p>
        <div className="hero-actions">
          <Link to="/login" className="btn btn-primary">
            Get started
          </Link>
          <a href="#how" className="btn btn-ghost">
            How it works
          </a>
        </div>
      </div>
      <div id="how" className="steps">
        <article>
          <h3>1. Verify</h3>
          <p>Sign in with phone OTP and upload your degree credentials.</p>
        </article>
        <article>
          <h3>2. Review</h3>
          <p>Coordinators approve education and activate your profile.</p>
        </article>
        <article>
          <h3>3. Connect</h3>
          <p>Browse verified members and express interest — mutual matches unlock next steps.</p>
        </article>
      </div>
    </section>
  );
}