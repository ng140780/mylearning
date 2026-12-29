import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { ProgressBar } from "../components/ProgressBar";
import { EmptyState, LoadingState } from "../components/States";
import { ApiError } from "../services/apiClient";
import { getProgressSummary } from "../services/activityService";
import type { ProgressItem, ProgressSummary } from "../types/activities";
import { useCurrentSession } from "../hooks/useCurrentSession";

function progressHref(item: ProgressItem) {
  if (!item.target_slug) {
    return item.target_type === "lesson" ? `/lessons/${item.target_id}` : null;
  }
  const routeByModel: Record<string, string> = {
    course: "courses",
    learningpathway: "pathways",
    academicprogramme: "programmes",
  };
  const route = routeByModel[item.target_type];
  return route ? `/${route}/${item.target_slug}` : null;
}

function progressTypeLabel(type: string) {
  const labels: Record<string, string> = {
    course: "Course",
    learningpathway: "Learning pathway",
    academicprogramme: "Academic programme",
  };
  return labels[type] ?? type;
}

export function MyLearningPage() {
  const [summary, setSummary] = useState<ProgressSummary | null>(null);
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
      .then((response) => active && setSummary(response))
      .catch((cause: unknown) => {
        if (!active) return;
        if (cause instanceof ApiError && cause.status === 403) {
          setNeedsSignInAfterRequest(true);
        } else {
          setError(
            cause instanceof Error
              ? cause.message
              : "Unable to load your learning.",
          );
        }
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [session, sessionError, sessionLoading]);

  const isLoading =
    sessionLoading || (Boolean(session?.authenticated) && loading);
  const needsSignIn =
    needsSignInAfterRequest ||
    (!sessionLoading && !session?.authenticated && !sessionError);
  const displayedError = sessionError || error;
  const learningItems = summary
    ? [
        ...(summary.by_type.course ?? []),
        ...(summary.by_type.learningpathway ?? []),
        ...(summary.by_type.academicprogramme ?? []),
      ]
    : [];

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">
          Personal learning
        </p>
        <h1 className="font-headline text-headline-lg font-bold">
          My learning
        </h1>
        <p className="mt-1 text-body-md text-on-surface-variant">
          Continue from the progress recorded on your account.
        </p>
      </header>
      {isLoading && <LoadingState label="Loading your learning" />}
      {needsSignIn && (
        <Card className="p-5">
          <p className="text-body-md text-on-surface-variant">
            Sign in to view your private learning progress.
          </p>
          <Link
            to="/login"
            className="mt-3 inline-block font-semibold text-primary underline"
          >
            Sign in
          </Link>
        </Card>
      )}
      {displayedError && (
        <Card className="border-error bg-error-container p-5" role="alert">
          {displayedError}
        </Card>
      )}
      {!isLoading &&
        session?.authenticated &&
        summary &&
        learningItems.length === 0 && (
        <EmptyState
          title="No learning progress yet"
          description="Open a course and complete a lesson to start tracking your learning."
        />
      )}
      {!isLoading &&
        session?.authenticated &&
        summary &&
        learningItems.length > 0 && (
        <section className="flex flex-col gap-3">
          {learningItems.map((item) => {
            const href = progressHref(item);
            return (
              <Card
                key={`${item.target_type}-${item.target_id}`}
                className="flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <p className="text-label-sm uppercase tracking-wide text-on-surface-variant">
                    {progressTypeLabel(item.target_type)}
                  </p>
                  <h2 className="mt-1 font-headline text-headline-sm font-semibold">
                    {href ? (
                      <Link to={href} className="hover:text-primary">
                        {item.target_label}
                      </Link>
                    ) : (
                      item.target_label
                    )}
                  </h2>
                </div>
                <div className="flex min-w-48 items-center gap-3">
                  <ProgressBar value={Number(item.completion_percent)} />
                  <span className="font-mono text-mono-sm">
                    {Math.round(Number(item.completion_percent))}%
                  </span>
                  <Badge
                    tone={item.status === "completed" ? "success" : "neutral"}
                  >
                    {item.status.replace("_", " ")}
                  </Badge>
                </div>
              </Card>
            );
          })}
        </section>
      )}
    </div>
  );
}
