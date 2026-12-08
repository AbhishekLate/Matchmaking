import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { ApiClientError } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export function LoginPage() {
  const { user, requestOtp, loginWithOtp } = useAuth();
  const navigate = useNavigate();
  const [phone, setPhone] = useState("");
  const [otp, setOtp] = useState("");
  const [step, setStep] = useState<"phone" | "otp">("phone");
  const [devOtp, setDevOtp] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/dashboard" replace />;

  async function onRequestOtp(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const code = await requestOtp(phone.trim());
      setDevOtp(code);
      if (code) setOtp(code);
      setStep("otp");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Could not send OTP");
    } finally {
      setBusy(false);
    }
  }

  async function onVerify(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await loginWithOtp(phone.trim(), otp.trim());
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : "Invalid OTP");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-card">
      <h1>Sign in</h1>
      <p className="muted">Use your mobile number. No password needed.</p>
      {step === "phone" ? (
        <form onSubmit={onRequestOtp} className="form">
          <label>
            Phone (with country code)
            <input
              type="tel"
              required
              placeholder="+919876543210"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
            />
          </label>
          {error && <p className="error">{error}</p>}
          <button type="submit" className="btn btn-primary" disabled={busy}>
            {busy ? "Sending…" : "Send OTP"}
          </button>
        </form>
      ) : (
        <form onSubmit={onVerify} className="form">
          <p className="muted">
            OTP sent to <strong>{phone}</strong>
          </p>
          {devOtp && (
            <p className="dev-banner">
              Development mode: OTP is <code>{devOtp}</code>
            </p>
          )}
          <label>
            One-time password
            <input
              type="text"
              required
              inputMode="numeric"
              value={otp}
              onChange={(e) => setOtp(e.target.value)}
            />
          </label>
          {error && <p className="error">{error}</p>}
          <button type="submit" className="btn btn-primary" disabled={busy}>
            {busy ? "Verifying…" : "Verify & continue"}
          </button>
          <button type="button" className="btn btn-ghost" onClick={() => setStep("phone")}>
            Change number
          </button>
        </form>
      )}
    </div>
  );
}