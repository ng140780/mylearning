import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { ProgressBar } from "../components/ProgressBar";
import { EmptyState, LoadingState } from "../components/States";
import { ApiError } from "../services/apiClient";
import { getProgressSummary } from "../services/activityService";
import type { ProgressSummary } from "../types/activities";
import { useCurrentSession } from "../hooks/useCurrentSession";

export function ProgressDashboardPage({
  title = "Dashboard",
}: {
  title?: string;
}) {
  const [summary, setSummary] = useState<ProgressSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [authRequiredAfterRequest, setAuthRequiredAfterRequest] =
    useState(false);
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
          setAuthRequiredAfterRequest(true);
        } else {
          setError(
            cause instanceof Error ? cause.message : "Unable to load progress.",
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
  const authRequired =
    authRequiredAfterRequest ||
    (!sessionLoading && !session?.authenticated && !sessionError);
  const displayedError = sessionError || error;

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">
          Learning overview
        </p>
        <h1 className="font-headline text-headline-lg font-bold">{title}</h1>
        <p className="mt-1 text-body-md text-on-surface-variant">
          Progress is calculated from your completed lessons and required
          learning activities.
        </p>
      </header>
      {isLoading && <LoadingState label="Loading your learning progress" />}
      {(displayedError || authRequired) && (
        <Card className="border-error bg-error-container p-5" role="alert">
          <p className="text-on-error-container">
            {displayedError ||
              "Sign in to view your private learning progress."}
          </p>
          {authRequired && (
            <Link
              to="/login"
              className="mt-2 inline-block font-semibold text-primary underline"
            >
              Sign in to view your private learning data
            </Link>
          )}
        </Card>
      )}
      {!isLoading && session?.authenticated && summary && (
        <>
          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <MetricCard label="Tracked items" value={summary.counts.tracked} />
            <MetricCard label="Completed" value={summary.counts.completed} />
            <MetricCard
              label="In progress"
              value={summary.counts.in_progress}
            />
            <MetricCard
              label="Time logged"
              value={`${Math.floor(summary.counts.time_spent_seconds / 3600)}h ${Math.floor((summary.counts.time_spent_seconds % 3600) / 60)}m`}
            />
          </section>
          <ProgressGroup
            title="Courses"
            items={summary.by_type.course ?? []}
            fallback="Your course progress will appear here after you complete lessons."
          />
          <ProgressGroup
            title="Learning pathways"
            items={summary.by_type.learningpathway ?? []}
            fallback="Join a pathway and its required courses will be tracked here."
          />
          <ProgressGroup
            title="Academic programmes"
            items={summary.by_type.academicprogramme ?? []}
            fallback="Programme structure progress will be calculated from its courses and activities."
          />
          <ProgressGroup
            title="Activities and assessments"
            items={[
              ...(summary.by_type.learningactivity ?? []),
              ...(summary.by_type.programmenode ?? []),
            ]}
            fallback="Quiz attempts, project submissions, and assessment results will appear here."
          />
          <Card className="overflow-hidden">
            <h2 className="border-b border-outline-variant bg-surface-container-low px-5 py-3 font-headline text-headline-sm">
              Recently updated
            </h2>
            {summary.recent.length ? (
              <ul className="divide-y divide-surface-container-high">
                {summary.recent.map((item) => (
                  <li
                    key={item.id}
                    className="flex flex-wrap items-center justify-between gap-3 px-5 py-3"
                  >
                    <span className="text-body-md">{item.target_label}</span>
                    <div className="flex items-center gap-3">
                      <Badge
                        tone={
                          item.status === "completed" ? "success" : "neutral"
                        }
                      >
                        {item.status.replace("_", " ")}
                      </Badge>
                      <span className="font-mono text-mono-sm">
                        {Math.round(Number(item.completion_percent))}%
                      </span>
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <div className="p-5">
                <EmptyState
                  title="No progress recorded"
                  description="Complete a lesson or learning activity to begin your progress history."
                />
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  );
}

function MetricCard({
  label,
  value,
}: {
  label: string;
  value: string | number;
}) {
  return (
    <Card className="p-5">
      <p className="text-label-md text-on-surface-variant">{label}</p>
      <p className="mt-2 font-headline text-headline-md font-bold">{value}</p>
    </Card>
  );
}

function ProgressGroup({
  title,
  items,
  fallback,
}: {
  title: string;
  items: ProgressSummary["recent"];
  fallback: string;
}) {
  return (
    <Card className="p-5">
      <h2 className="font-headline text-headline-md">{title}</h2>
      {items.length === 0 ? (
        <p className="mt-2 text-body-sm text-on-surface-variant">{fallback}</p>
      ) : (
        <ul className="mt-4 flex flex-col gap-4">
          {items.map((item) => (
            <li key={item.id}>
              <div className="mb-1 flex justify-between gap-3 text-body-sm">
                <span>{item.target_label}</span>
                <span className="font-mono text-mono-sm">
                  {Math.round(Number(item.completion_percent))}%
                </span>
              </div>
              <ProgressBar
                value={Number(item.completion_percent)}
                label={`${item.target_label} progress`}
              />
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
