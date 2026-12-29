import type { ReactNode } from "react";
import { Link } from "react-router-dom";

import { Card } from "./Card";
import { LoadingState } from "./States";
import { useCurrentSession } from "../hooks/useCurrentSession";

export function StaffOnly({ children }: { children: ReactNode }) {
  const { session, isLoading, error } = useCurrentSession();

  if (isLoading) return <LoadingState label="Checking account permissions" />;
  if (error) {
    return (
      <Card className="border-error bg-error-container p-4" role="alert">
        {error}
      </Card>
    );
  }
  if (!session?.authenticated) {
    return (
      <p className="text-body-sm text-on-surface-variant">
        Sign in with a staff account to manage this content.{" "}
        <Link to="/login" className="font-semibold text-primary underline">
          Sign in
        </Link>
      </p>
    );
  }
  if (!session.is_staff) {
    return (
      <p className="text-body-sm text-on-surface-variant">
        This management action is available to staff accounts only.
      </p>
    );
  }
  return <>{children}</>;
}
