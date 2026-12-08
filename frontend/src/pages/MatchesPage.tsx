import { useEffect, useState } from "react";
import { apiGet, apiPost, ApiClientError } from "../api/client";
import type { InterestPublic, MutualMatchPublic, ProfilePublic } from "../types/api";

export function MatchesPage() {
  const [interests, setInterests] = useState<InterestPublic[]>([]);
  const [matches, setMatches] = useState<MutualMatchPublic[]>([]);
  const [myProfileId, setMyProfileId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  function reload() {
    Promise.all([
      apiGet<ProfilePublic>("/api/v1/profiles/me").catch(() => null),
      apiGet<InterestPublic[]>("/api/v1/matching/interests"),
      apiGet<MutualMatchPublic[]>("/api/v1/matching/matches"),
    ])
      .then(([profile, i, m]) => {
        setMyProfileId(profile?.id ?? null);
        setInterests(i);
        setMatches(m);
      })
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    reload();
  }, []);

  async function respond(id: string, accept: boolean) {
    try {
      await apiPost(`/api/v1/matching/interests/${id}/respond`, { accept });
      reload();
    } catch (err) {
      alert(err instanceof ApiClientError ? err.message : "Action failed");
    }
  }

  if (loading) return <p className="muted">Loading…</p>;

  const pendingIncoming = interests.filter(
    (i) => i.status === "pending" && i.to_profile_id === myProfileId,
  );

  return (
    <div className="page">
      <h1>Interests & matches</h1>

      <section className="card">
        <h2>Mutual matches</h2>
        {matches.length === 0 ? (
          <p className="muted">No mutual matches yet.</p>
        ) : (
          <ul className="list">
            {matches.map((m) => (
              <li key={m.id}>
                Profiles {m.profile_a_id.slice(0, 8)}… ↔ {m.profile_b_id.slice(0, 8)}…
                <span className="muted"> · {new Date(m.created_at).toLocaleDateString()}</span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card">
        <h2>Pending incoming interests</h2>
        {pendingIncoming.length === 0 ? (
          <p className="muted">Nothing awaiting your response.</p>
        ) : (
          <ul className="list">
            {pendingIncoming.map((i) => (
              <li key={i.id} className="interest-row">
                <span>From profile {i.from_profile_id.slice(0, 8)}…</span>
                {i.message && <p className="muted small">{i.message}</p>}
                <div className="row-actions">
                  <button
                    type="button"
                    className="btn btn-primary"
                    onClick={() => respond(i.id, true)}
                  >
                    Accept
                  </button>
                  <button type="button" className="btn btn-ghost" onClick={() => respond(i.id, false)}>
                    Decline
                  </button>
                </div>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card">
        <h2>All interest activity</h2>
        <ul className="list compact">
          {interests.map((i) => (
            <li key={i.id}>
              {i.from_profile_id.slice(0, 8)} → {i.to_profile_id.slice(0, 8)} ·{" "}
              <span className={`badge badge-${i.status}`}>{i.status}</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}