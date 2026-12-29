import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Card } from "./Card";
import { ProgressBar } from "./ProgressBar";
import { ApiError } from "../services/apiClient";
import { getProgressSummary } from "../services/activityService";
import type { ProgressItem, ProgressSummary } from "../types/activities";
import { useCurrentSession } from "../hooks/useCurrentSession";

type ProgressTargetType = "course" | "learningpathway" | "academicprogramme";

export function TargetProgressCard({
  targetType,
  targetId,
  title,
}: {
  targetType: ProgressTargetType;
  targetId: number;
  title: string;
}) {
  const [progress, setProgress] = useState<ProgressItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [needsSignInAfterRequest, setNeedsSignInAfterRequest] = useState(false);
  const {
    session,
    isLoading: sessionLoading,
    error: sessionError,
  } = useCurrentSession();

  useEffect(() => {
    if (sessionLoading || !session?.authenticated) return;

    let active = true;
    getProgressSummary()
      .then((summary: ProgressSummary) => {
        const matching = summary.by_type[targetType]?.find(
          (item) => item.target_id === targetId,
        );
        if (active) setProgress(matching ?? null);
      })
      .catch((cause: unknown) => {
        if (active) {
          if (cause instanceof ApiError && cause.status === 403) {
            setNeedsSignInAfterRequest(true);
          } else {
            setError(
              cause instanceof Error
                ? cause.message
                : "Unable to load progress.",
            );
          }
        }
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [session, sessionError, sessionLoading, targetId, targetType]);

  const isLoading =
    sessionLoading || (Boolean(session?.authenticated) && loading);
  const needsSignIn =
    needsSignInAfterRequest ||
    (!sessionLoading && !session?.authenticated && !sessionError);
  const displayedError = sessionError || error;

  return (
    <Card className="p-5">
      <div className="flex items-center justify-between gap-3">
        <h2 className="font-headline text-headline-sm">{title} progress</h2>
        {progress && (
          <span className="font-mono text-mono-sm">
            {Math.round(Number(progress.completion_percent))}%
          </span>
        )}
      </div>
      <div className="mt-3">
        <ProgressBar
          value={Number(progress?.completion_percent ?? 0)}
          label={`${title} progress`}
        />
      </div>
      {isLoading && (
        <p className="mt-2 text-body-sm text-on-surface-variant">
          Loading your progress…
        </p>
      )}
      {!isLoading &&
        session?.authenticated &&
        !progress &&
        !displayedError && (
        <p className="mt-2 text-body-sm text-on-surface-variant">
          No progress recorded yet.
        </p>
      )}
      {(displayedError || needsSignIn) && (
        <p className="mt-2 text-body-sm text-error" role="alert">
          {needsSignIn ? (
            <>
              Sign in to view your private progress.{" "}
              <Link to="/login" className="font-semibold underline">
                Sign in
              </Link>
            </>
          ) : (
            displayedError
          )}
        </p>
      )}
    </Card>
  );
}
