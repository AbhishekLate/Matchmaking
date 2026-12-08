import { useEffect, useState } from "react";
import { apiGet, apiPost, ApiClientError } from "../api/client";
import type { PaginatedProfiles, ProfilePublic } from "../types/api";

export function BrowsePage() {
  const [city, setCity] = useState("");
  const [data, setData] = useState<PaginatedProfiles | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  function load(offset = 0) {
    setError(null);
    const params = new URLSearchParams({ limit: "20", offset: String(offset) });
    if (city.trim()) params.set("city", city.trim());
    apiGet<PaginatedProfiles>(`/api/v1/profiles/browse?${params}`)
      .then(setData)
      .catch((err) =>
        setError(err instanceof ApiClientError ? err.message : "Could not load profiles"),
      );
  }

  useEffect(() => {
    load();
  }, []);

  async function expressInterest(profile: ProfilePublic) {
    setBusyId(profile.id);
    try {
      await apiPost("/api/v1/matching/interests", {
        to_profile_id: profile.id,
        message: "I would like to connect.",
      });
      alert(`Interest sent to ${profile.display_name}.`);
    } catch (err) {
      alert(err instanceof ApiClientError ? err.message : "Could not send interest");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="page">
      <h1>Browse profiles</h1>
      <p className="muted">Only active profiles with verified degrees are listed.</p>

      <div className="toolbar">
        <input
          placeholder="Filter by city"
          value={city}
          onChange={(e) => setCity(e.target.value)}
        />
        <button type="button" className="btn btn-primary" onClick={() => load()}>
          Search
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="profile-grid">
        {data?.items.map((p) => (
          <article key={p.id} className="profile-card">
            <h3>{p.display_name}</h3>
            <p className="muted">
              {p.profession ?? "—"} · {p.city}, {p.state}
            </p>
            <p>{p.about?.slice(0, 120) ?? "No bio yet."}</p>
            <button
              type="button"
              className="btn btn-primary"
              disabled={busyId === p.id}
              onClick={() => expressInterest(p)}
            >
              Express interest
            </button>
          </article>
        ))}
      </div>
      {data && data.items.length === 0 && !error && (
        <p className="muted">No profiles match. Try another city or complete your verification.</p>
      )}
    </div>
  );
}