import { useEffect, useState, type FormEvent } from "react";
import { apiGet, apiPostForm, ApiClientError } from "../api/client";
import type { DegreeLevel, EducationPublic } from "../types/api";

export function EducationPage() {
  const [items, setItems] = useState<EducationPublic[]>([]);
  const [degreeLevel, setDegreeLevel] = useState<DegreeLevel>("bachelors");
  const [field, setField] = useState("");
  const [institution, setInstitution] = useState("");
  const [year, setYear] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  function load() {
    apiGet<EducationPublic[]>("/api/v1/education/me").then(setItems).catch(() => setItems([]));
  }

  useEffect(() => {
    load();
  }, []);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setMessage(null);
    const form = new FormData();
    form.append("degree_level", degreeLevel);
    form.append("field_of_study", field);
    form.append("institution", institution);
    if (year) form.append("graduation_year", year);
    if (file) form.append("document", file);
    try {
      await apiPostForm<EducationPublic>("/api/v1/education/me", form);
      setMessage("Education credential added.");
      setField("");
      setInstitution("");
      setYear("");
      setFile(null);
      load();
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Upload failed");
    }
  }

  return (
    <div className="page">
      <h1>Education credentials</h1>
      <p className="muted">Upload degree details for coordinator verification.</p>

      <div className="grid-2">
        <form onSubmit={onSubmit} className="card form">
          <h2>Add credential</h2>
          <label>
            Degree level
            <select
              value={degreeLevel}
              onChange={(e) => setDegreeLevel(e.target.value as DegreeLevel)}
            >
              <option value="diploma">Diploma</option>
              <option value="bachelors">Bachelors</option>
              <option value="masters">Masters</option>
              <option value="doctorate">Doctorate</option>
              <option value="professional">Professional</option>
            </select>
          </label>
          <label>
            Field of study
            <input required value={field} onChange={(e) => setField(e.target.value)} />
          </label>
          <label>
            Institution
            <input required value={institution} onChange={(e) => setInstitution(e.target.value)} />
          </label>
          <label>
            Graduation year
            <input type="number" value={year} onChange={(e) => setYear(e.target.value)} />
          </label>
          <label>
            Degree document (PDF or image)
            <input
              type="file"
              accept=".pdf,.jpg,.jpeg,.png,.webp"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </label>
          {error && <p className="error">{error}</p>}
          {message && <p className="success">{message}</p>}
          <button type="submit" className="btn btn-primary">
            Upload
          </button>
        </form>

        <section className="card">
          <h2>Your credentials</h2>
          {items.length === 0 ? (
            <p className="muted">None yet.</p>
          ) : (
            <ul className="list">
              {items.map((e) => (
                <li key={e.id}>
                  <strong>
                    {e.degree_level} — {e.field_of_study}
                  </strong>
                  <br />
                  {e.institution}
                  {e.graduation_year ? ` · ${e.graduation_year}` : ""}
                  <br />
                  <span className={`badge badge-${e.verification_status}`}>
                    {e.verification_status}
                  </span>
                  {e.reviewer_notes && (
                    <p className="muted small">Note: {e.reviewer_notes}</p>
                  )}
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  );
}