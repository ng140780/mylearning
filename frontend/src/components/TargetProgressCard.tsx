import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Card } from "./Card";
import { ProgressBar } from "./ProgressBar";
import { getProgressSummary } from "../services/activityService";
import type { ProgressItem, ProgressSummary } from "../types/activities";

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

  useEffect(() => {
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
          setError(
            cause instanceof Error ? cause.message : "Unable to load progress.",
          );
        }
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [targetId, targetType]);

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
      {loading && (
        <p className="mt-2 text-body-sm text-on-surface-variant">
          Loading your progress…
        </p>
      )}
      {!loading && !progress && !error && (
        <p className="mt-2 text-body-sm text-on-surface-variant">
          No progress recorded yet.
        </p>
      )}
      {error && (
        <p className="mt-2 text-body-sm text-error" role="alert">
          {error.includes("403") ? (
            <>
              Sign in to view your private progress.{" "}
              <Link to="/login" className="font-semibold underline">
                Sign in
              </Link>
            </>
          ) : (
            error
          )}
        </p>
      )}
    </Card>
  );
}
