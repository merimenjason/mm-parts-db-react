import { FormEvent, useState } from "react";
import { login } from "../api/client";

export function LoginPage({ onLoggedIn }: { onLoggedIn: () => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [shaking, setShaking] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      await login(email, password);
      onLoggedIn();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
      setShaking(true);
      setTimeout(() => setShaking(false), 350);
    }
  }

  return (
    <div id="gate">
      <div className={`gate-card${shaking ? " shake" : ""}`}>
        <div className="gate-stamp">Restricted</div>
        <h2>Access<br />required</h2>
        <p>Sign in to open the Parts Price Ledger.</p>
        <form onSubmit={submit}>
          <label htmlFor="email">Email</label>
          <input
            id="email"
            type="email"
            autoComplete="username"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          {error && <p className="gate-error show">{error}</p>}
          <button type="submit">Unlock ledger</button>
        </form>
      </div>
    </div>
  );
}
