import { useEffect, useState, type FormEvent } from "react";
import { apiGet, apiPatch, apiPost, ApiClientError } from "../api/client";
import type { Gender, ProfilePublic } from "../types/api";

const emptyForm = {
  display_name: "",
  gender: "female" as Gender,
  date_of_birth: "",
  city: "",
  state: "",
  country: "India",
  profession: "",
  about: "",
  partner_expectations: "",
  religion: "",
  mother_tongue: "",
  visibility: "members",
};

export function ProfilePage() {
  const [profile, setProfile] = useState<ProfilePublic | null>(null);
  const [form, setForm] = useState(emptyForm);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    apiGet<ProfilePublic>("/api/v1/profiles/me")
      .then((p) => {
        setProfile(p);
        setForm({
          display_name: p.display_name,
          gender: p.gender,
          date_of_birth: p.date_of_birth,
          city: p.city,
          state: p.state,
          country: p.country,
          profession: p.profession ?? "",
          about: p.about ?? "",
          partner_expectations: p.partner_expectations ?? "",
          religion: p.religion ?? "",
          mother_tongue: p.mother_tongue ?? "",
          visibility: p.visibility,
        });
      })
      .catch(() => setProfile(null))
      .finally(() => setLoading(false));
  }, []);

  function update<K extends keyof typeof form>(key: K, value: (typeof form)[K]) {
    setForm((f) => ({ ...f, [key]: value }));
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setMessage(null);
    setError(null);
    const payload = {
      ...form,
      profession: form.profession || null,
      about: form.about || null,
      partner_expectations: form.partner_expectations || null,
      religion: form.religion || null,
      mother_tongue: form.mother_tongue || null,
    };
    try {
      const saved = profile
        ? await apiPatch<ProfilePublic>("/api/v1/profiles/me", payload)
        : await apiPost<ProfilePublic>("/api/v1/profiles", payload);
      setProfile(saved);
      setMessage("Profile saved.");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Save failed");
    }
  }

  async function submitVerification() {
    setMessage(null);
    setError(null);
    try {
      const p = await apiPost<ProfilePublic>("/api/v1/profiles/me/submit-verification", {});
      setProfile(p);
      setMessage("Submitted for coordinator verification.");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Submit failed");
    }
  }

  if (loading) return <p className="muted">Loading profile…</p>;

  return (
    <div className="page narrow">
      <h1>{profile ? "Edit profile" : "Create profile"}</h1>
      <form onSubmit={onSubmit} className="form">
        <div className="form-row">
          <label>
            Display name
            <input
              required
              value={form.display_name}
              onChange={(e) => update("display_name", e.target.value)}
            />
          </label>
          <label>
            Gender
            <select value={form.gender} onChange={(e) => update("gender", e.target.value as Gender)}>
              <option value="female">Female</option>
              <option value="male">Male</option>
              <option value="other">Other</option>
            </select>
          </label>
        </div>
        <label>
          Date of birth
          <input
            type="date"
            required
            value={form.date_of_birth}
            onChange={(e) => update("date_of_birth", e.target.value)}
            disabled={!!profile}
          />
        </label>
        <div className="form-row">
          <label>
            City
            <input required value={form.city} onChange={(e) => update("city", e.target.value)} />
          </label>
          <label>
            State
            <input required value={form.state} onChange={(e) => update("state", e.target.value)} />
          </label>
        </div>
        <label>
          Profession
          <input value={form.profession} onChange={(e) => update("profession", e.target.value)} />
        </label>
        <label>
          About you
          <textarea rows={4} value={form.about} onChange={(e) => update("about", e.target.value)} />
        </label>
        <label>
          Partner expectations
          <textarea
            rows={3}
            value={form.partner_expectations}
            onChange={(e) => update("partner_expectations", e.target.value)}
          />
        </label>
        <div className="form-row">
          <label>
            Religion
            <input value={form.religion} onChange={(e) => update("religion", e.target.value)} />
          </label>
          <label>
            Mother tongue
            <input
              value={form.mother_tongue}
              onChange={(e) => update("mother_tongue", e.target.value)}
            />
          </label>
        </div>
        <label>
          Who can browse your profile
          <select value={form.visibility} onChange={(e) => update("visibility", e.target.value)}>
            <option value="curator_only">Coordinators only (recommended initially)</option>
            <option value="members">Verified members</option>
          </select>
        </label>
        {error && <p className="error">{error}</p>}
        {message && <p className="success">{message}</p>}
        <button type="submit" className="btn btn-primary">
          Save profile
        </button>
      </form>
      {profile && profile.status === "draft" && (
        <section className="card">
          <h2>Ready to go live?</h2>
          <p className="muted">Add education first, then submit for coordinator review.</p>
          <button type="button" className="btn btn-primary" onClick={submitVerification}>
            Submit for verification
          </button>
        </section>
      )}
    </div>
  );
}