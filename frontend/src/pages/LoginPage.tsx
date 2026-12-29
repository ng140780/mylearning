import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Input } from "../components/FormControls";
import { login } from "../services/activityService";

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(username, password);
      const returnTo = (location.state as { from?: string } | null)?.from;
      navigate(returnTo ?? "/dashboard", { replace: true });
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-lg items-center px-4 py-10">
      <Card className="w-full p-6 sm:p-8">
        <p className="text-label-md uppercase tracking-wide text-primary">
          MyLearning account
        </p>
        <h1 className="mt-2 font-headline text-headline-lg font-bold">
          Sign in to continue
        </h1>
        <p className="mt-2 text-body-md text-on-surface-variant">
          Your submissions and learning progress are private to your account.
        </p>
        <form className="mt-6 flex flex-col gap-4" onSubmit={submit}>
          <label className="flex flex-col gap-1.5 text-label-md">
            Username
            <Input
              autoComplete="username"
              required
              value={username}
              onChange={(event) => setUsername(event.target.value)}
            />
          </label>
          <label className="flex flex-col gap-1.5 text-label-md">
            Password
            <Input
              type="password"
              autoComplete="current-password"
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          {error && (
            <p className="text-body-sm text-error" role="alert">
              {error}
            </p>
          )}
          <Button type="submit" disabled={submitting}>
            {submitting ? "Signing in…" : "Sign in"}
          </Button>
        </form>
        <Link
          to="/dashboard"
          className="mt-5 inline-block text-label-md text-primary hover:underline"
        >
          Return to MyLearning
        </Link>
      </Card>
    </main>
  );
}
