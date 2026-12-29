import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { ProgressBar } from "../components/ProgressBar";
import { EmptyState, LoadingState } from "../components/States";
import { getAssessment } from "../services/activityService";
import type { AssessmentDetail } from "../types/activities";

export function AssessmentResultsPage() {
  const { assessmentId = "" } = useParams();
  const [assessment, setAssessment] = useState<AssessmentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getAssessment(assessmentId)
      .then((response) => active && setAssessment(response))
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error
              ? cause.message
              : "Unable to load assessment results.",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [assessmentId]);

  if (loading) return <LoadingState label="Loading assessment results" />;
  if (error) {
    return (
      <Card
        className="border-error bg-error-container p-5 text-on-error-container"
        role="alert"
      >
        {error}
      </Card>
    );
  }
  if (!assessment) {
    return (
      <EmptyState
        title="Assessment unavailable"
        description="This assessment could not be found."
      />
    );
  }

  const result = assessment.learner_result;
  const score =
    result === null
      ? null
      : (result.weighted_percent / 100) * Number(assessment.maximum_marks);
  const passed = score !== null && score >= Number(assessment.pass_mark);

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">
          Assessment results
        </p>
        <h1 className="mt-1 font-headline text-headline-lg font-bold">
          {assessment.title}
        </h1>
        <p className="mt-2 text-body-md text-on-surface-variant">
          {assessment.description}
        </p>
      </header>
      {result ? (
        <Card className="flex flex-col gap-3 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <Badge tone={passed ? "success" : "warning"}>
              {passed ? "Passed" : "Not passed"}
            </Badge>
            <span className="text-label-md text-on-surface-variant">
              Pass mark: {assessment.pass_mark}
            </span>
          </div>
          <p className="font-headline text-headline-md font-bold">
            Score: {score?.toFixed(2)} / {assessment.maximum_marks}
          </p>
          <ProgressBar
            value={result.weighted_percent}
            label="Weighted assessment score"
          />
          <p className="text-body-sm text-on-surface-variant">
            {result.available_weight_percent}% of assessment components have
            results.
          </p>
        </Card>
      ) : (
        <Card className="p-5">
          <p className="text-body-md text-on-surface-variant">
            Sign in to view your learner-specific assessment result.{" "}
            <Link to="/login" className="font-semibold text-primary underline">
              Sign in
            </Link>
          </p>
        </Card>
      )}
      <Card className="overflow-hidden">
        <h2 className="border-b border-outline-variant bg-surface-container-low px-5 py-3 font-headline text-headline-sm">
          Assessment components
        </h2>
        <ul className="divide-y divide-surface-container-high">
          {assessment.components.map((component) => {
            const componentResult = result?.components.find(
              (item) => item.activity_id === component.activity,
            );
            return (
              <li key={component.id} className="px-5 py-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <p className="font-semibold">{component.activity_title}</p>
                    <p className="text-body-sm text-on-surface-variant">
                      {component.activity_type} · {component.weight_percent}%
                      weight
                      {component.required ? " · required" : ""}
                    </p>
                  </div>
                  <span className="font-mono text-mono-sm">
                    {componentResult?.score ?? "—"} /{" "}
                    {componentResult?.maximum_score ?? component.maximum_marks}
                  </span>
                </div>
                <div className="mt-3">
                  <ProgressBar
                    value={componentResult?.completion_percent ?? 0}
                    label={`${component.activity_title} completion`}
                  />
                </div>
              </li>
            );
          })}
        </ul>
        {assessment.components.length === 0 && (
          <div className="p-5">
            <EmptyState
              title="No assessment components"
              description="Components will appear here after they are configured."
            />
          </div>
        )}
      </Card>
    </div>
  );
}
