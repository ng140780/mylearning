import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { LoadingState } from "../components/States";
import { useCurrentSession } from "../hooks/useCurrentSession";
import { logout } from "../services/activityService";

export function SettingsPage() {
  const navigate = useNavigate();
  const { session, isLoading, error } = useCurrentSession();
  const [logoutError, setLogoutError] = useState("");
  const [isLoggingOut, setIsLoggingOut] = useState(false);

  async function signOut() {
    setLogoutError("");
    setIsLoggingOut(true);
    try {
      await logout();
      navigate("/login", { replace: true });
    } catch (cause) {
      setLogoutError(
        cause instanceof Error ? cause.message : "Unable to sign out.",
      );
    } finally {
      setIsLoggingOut(false);
    }
  }

  if (isLoading) return <LoadingState label="Loading account settings" />;
  if (error) {
    return (
      <Card className="border-error bg-error-container p-5" role="alert">
        {error}
      </Card>
    );
  }

  return (
    <Card className="max-w-2xl p-6">
      <h1 className="font-headline text-headline-lg font-bold">
        Account settings
      </h1>
      {session?.authenticated ? (
        <div className="mt-4 flex flex-col gap-3">
          <p>
            <span className="font-semibold">Username:</span> {session.username}
          </p>
          <p>
            <span className="font-semibold">Email:</span>{" "}
            {session.email || "Not provided"}
          </p>
          <p className="text-body-sm text-on-surface-variant">
            {session.is_staff
              ? "This account can manage published learning content."
              : "Learning submissions and progress are private to this account."}
          </p>
          {logoutError && (
            <p className="text-body-sm text-error" role="alert">
              {logoutError}
            </p>
          )}
          <Button
            variant="secondary"
            disabled={isLoggingOut}
            onClick={() => void signOut()}
          >
            {isLoggingOut ? "Signing out…" : "Sign out"}
          </Button>
          <a
            href="/api/personal/export/"
            className="inline-flex w-fit rounded px-4 py-2 text-label-md font-semibold text-primary underline"
            download
          >
            Export personal learning data
          </a>
        </div>
      ) : (
        <div className="mt-4 flex flex-col gap-3">
          <p className="text-body-md text-on-surface-variant">
            Sign in to view your account details and private learning data.
          </p>
          <Link to="/login" className="font-semibold text-primary underline">
            Sign in
          </Link>
        </div>
      )}
    </Card>
  );
}
