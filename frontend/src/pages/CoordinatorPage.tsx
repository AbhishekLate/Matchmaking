import { useEffect, useState, type FormEvent } from "react";
import { apiGet, apiPost, ApiClientError } from "../api/client";
import type { EducationPublic, IntroductionPublic } from "../types/api";

export function CoordinatorPage() {
  const [pending, setPending] = useState<EducationPublic[]>([]);
  const [introductions, setIntroductions] = useState<IntroductionPublic[]>([]);
  const [profileA, setProfileA] = useState("");
  const [profileB, setProfileB] = useState("");
  const [notes, setNotes] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  function load() {
    apiGet<EducationPublic[]>("/api/v1/education/pending").then(setPending).catch(() => setPending([]));
    apiGet<IntroductionPublic[]>("/api/v1/matching/introductions")
      .then(setIntroductions)
      .catch(() => setIntroductions([]));
  }

  useEffect(() => {
    load();
  }, []);

  async function review(id: string, approved: boolean) {
    const reviewer_notes = approved ? undefined : prompt("Rejection reason (optional)") ?? undefined;
    try {
      await apiPost(`/api/v1/education/${id}/review`, {
        verification_status: approved ? "approved" : "rejected",
        reviewer_notes,
      });
      load();
    } catch (err) {
      alert(err instanceof ApiClientError ? err.message : "Review failed");
    }
  }

  async function createIntroduction(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    try {
      await apiPost("/api/v1/matching/introductions", {
        profile_a_id: profileA.trim(),
        profile_b_id: profileB.trim(),
        coordinator_notes: notes || null,
      });
      setMessage("Introduction created.");
      setProfileA("");
      setProfileB("");
      setNotes("");
      load();
    } catch (err) {
      alert(err instanceof ApiClientError ? err.message : "Could not create introduction");
    }
  }

  return (
    <div className="page">
      <h1>Coordinator panel</h1>
      <p className="muted">Review education proofs and facilitate introductions.</p>

      <section className="card">
        <h2>Pending education ({pending.length})</h2>
        {pending.length === 0 ? (
          <p className="muted">Queue is empty.</p>
        ) : (
          <ul className="list">
            {pending.map((e) => (
              <li key={e.id} className="interest-row">
                <p>
                  <strong>{e.degree_level}</strong> — {e.field_of_study} @ {e.institution}
                </p>
                <p className="muted small">Profile {e.profile_id}</p>
                <div className="row-actions">
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={() => review(e.id, true)}
                  >
                    Approve
                  </button>
                  <button type="button" className="btn btn-ghost" onClick={() => review(e.id, false)}>
                    Reject
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card">
        <h2>Create introduction</h2>
        <form onSubmit={createIntroduction} className="form">
          <label>
            Profile A ID (UUID)
            <input required value={profileA} onChange={(e) => setProfileA(e.target.value)} />
          </label>
          <label>
            Profile B ID (UUID)
            <input required value={profileB} onChange={(e) => setProfileB(e.target.value)} />
          </label>
          <label>
            Notes
            <textarea rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
          </label>
          {message && <p className="success">{message}</p>}
          <button type="submit" className="btn btn-primary">
            Propose introduction
          </button>
        </form>
      </section>

      <section className="card">
        <h2>Recent introductions</h2>
        <ul className="list compact">
          {introductions.map((i) => (
            <li key={i.id}>
              {i.profile_a_id.slice(0, 8)} ↔ {i.profile_b_id.slice(0, 8)} ·{" "}
              <span className="badge">{i.status}</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}