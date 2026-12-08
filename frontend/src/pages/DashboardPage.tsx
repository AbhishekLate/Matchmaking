import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiGet } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import type { EducationPublic, ProfilePublic } from "../types/api";

export function DashboardPage() {
  const { user } = useAuth();
  const [profile, setProfile] = useState<ProfilePublic | null | undefined>(undefined);
  const [education, setEducation] = useState<EducationPublic[]>([]);

  useEffect(() => {
    apiGet<ProfilePublic>("/api/v1/profiles/me")
      .then(setProfile)
      .catch(() => setProfile(null));
    apiGet<EducationPublic[]>("/api/v1/education/me")
      .then(setEducation)
      .catch(() => setEducation([]));
  }, []);

  const isCoordinator = user?.role === "coordinator" || user?.role === "admin";

  return (
    <div className="page">
      <h1>Welcome</h1>
      <p className="muted">
        Signed in as <strong>{user?.phone}</strong> · role <strong>{user?.role}</strong>
      </p>

      <div className="grid-2">
        <section className="card">
          <h2>Profile status</h2>
          {profile === undefined ? (
            <p className="muted">Loading…</p>
          ) : profile === null ? (
            <>
              <p>You have not created a matrimony profile yet.</p>
              <Link to="/profile" className="btn btn-primary">
                Create profile
              </Link>
            </>
          ) : (
            <>
              <p>
                <strong>{profile.display_name}</strong> · {profile.city}, {profile.state}
              </p>
              <p>
                Status: <span className={`badge badge-${profile.status}`}>{profile.status}</span>
              </p>
              <p>
                Verified degree: {profile.has_verified_degree ? "Yes" : "Pending / none"}
              </p>
              <Link to="/profile" className="btn btn-ghost">
                Edit profile
              </Link>
            </>
          )}
        </section>

        <section className="card">
          <h2>Education</h2>
          {education.length === 0 ? (
            <>
              <p>Add at least one degree before submitting for verification.</p>
              <Link to="/education" className="btn btn-primary">
                Add education
              </Link>
            </>
          ) : (
            <ul className="list">
              {education.map((e) => (
                <li key={e.id}>
                  {e.degree_level} — {e.institution}{" "}
                  <span className={`badge badge-${e.verification_status}`}>
                    {e.verification_status}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>

      {isCoordinator && (
        <section className="card highlight">
          <h2>Coordinator tools</h2>
          <p>Review pending degrees and create introductions for members.</p>
          <Link to="/coordinator" className="btn btn-primary">
            Open coordinator panel
          </Link>
        </section>
      )}

      {user?.role === "member" && profile && (
        <section className="card">
          <h2>Next steps</h2>
          <ol className="checklist">
            <li className={education.length > 0 ? "done" : ""}>Add education credentials</li>
            <li className={profile.status !== "draft" ? "done" : ""}>Submit for verification</li>
            <li className={profile.status === "active" ? "done" : ""}>Profile active</li>
            <li>Browse and express interest</li>
          </ol>
        </section>
      )}
    </div>
  );
}