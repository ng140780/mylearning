import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { ApiError } from "../services/apiClient";
import { Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import {
  getAssignment,
  getSubmissions,
  saveSubmission,
} from "../services/activityService";
import type { ActivitySubmission, LearningActivity } from "../types/activities";

export function AssignmentPage() {
  const { assignmentId = "" } = useParams();
  const [activity, setActivity] = useState<LearningActivity | null>(null);
  const [submissions, setSubmissions] = useState<ActivitySubmission[]>([]);
  const [submissionText, setSubmissionText] = useState("");
  const [repositoryUrl, setRepositoryUrl] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [seconds, setSeconds] = useState(0);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [authRequired, setAuthRequired] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    let active = true;
    Promise.all([
      getAssignment(assignmentId),
      getSubmissions(assignmentId).catch((cause: unknown) => {
        if (cause instanceof ApiError && cause.status === 403 && active) {
          setAuthRequired(true);
          return [];
        }
        throw cause;
      }),
    ])
      .then(([activityData, submissionData]) => {
        if (!active) return;
        setActivity(activityData);
        setSubmissions(submissionData);
      })
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error ? cause.message : "Unable to load activity",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [assignmentId]);

  async function submit(status: "draft" | "submitted") {
    setSaving(true);
    setError("");
    setMessage("");
    try {
      const created = await saveSubmission(assignmentId, {
        status,
        submission_text: submissionText,
        repository_url: repositoryUrl,
        files,
        time_spent_seconds: seconds,
      });
      setSubmissions((current) => [created, ...current]);
      setFiles([]);
      setMessage(status === "draft" ? "Draft saved." : "Submission received.");
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 403) {
        setAuthRequired(true);
      }
      setError(
        cause instanceof Error ? cause.message : "Unable to save submission",
      );
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <LoadingState label="Loading assignment" />;
  if (!activity) {
    return (
      <EmptyState
        title="Activity unavailable"
        description={error || "This activity could not be found."}
      />
    );
  }

  const latest = submissions[0];
  const acceptedExtensions =
    ".pdf,.txt,.md,.zip,.html,.css,.js,.py,.png,.jpg,.jpeg";

  return (
    <div className="grid items-start gap-6 lg:grid-cols-3">
      <main className="flex flex-col gap-6 lg:col-span-2">
        <Card className="flex flex-col gap-3 p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <Badge
              tone={
                activity.activity_type === "project" ? "warning" : "primary"
              }
            >
              {activity.activity_type}
            </Badge>
            <span className="text-label-md text-on-surface-variant">
              {activity.maximum_marks} marks
            </span>
          </div>
          <h1 className="font-headline text-headline-lg font-bold">
            {activity.title}
          </h1>
          <p className="max-w-prose text-body-md text-on-surface-variant">
            {activity.description}
          </p>
          {activity.due_at && (
            <p className="text-label-md text-warning">
              Due {new Date(activity.due_at).toLocaleString()}
            </p>
          )}
        </Card>
        <Card className="flex flex-col gap-3 p-5">
          <h2 className="font-headline text-headline-sm">Instructions</h2>
          <p className="whitespace-pre-wrap text-body-md text-on-surface-variant">
            {activity.instructions ||
              "No additional instructions have been provided."}
          </p>
        </Card>
        {activity.requirements.length > 0 && (
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Requirements</h2>
            <ul className="mt-3 list-disc space-y-2 pl-5 text-body-md text-on-surface-variant">
              {activity.requirements.map((requirement) => (
                <li key={requirement}>{requirement}</li>
              ))}
            </ul>
          </Card>
        )}
        <Card className="flex flex-col gap-4 p-5">
          <h2 className="font-headline text-headline-sm">Your submission</h2>
          <label className="flex flex-col gap-2 text-label-md">
            Submission text
            <Textarea
              rows={6}
              value={submissionText}
              onChange={(event) => setSubmissionText(event.target.value)}
              placeholder="Describe or paste your work"
            />
          </label>
          <label className="flex flex-col gap-2 text-label-md">
            Repository URL (optional)
            <input
              type="url"
              className="min-h-10 rounded border border-outline-variant bg-surface-container-low px-3 font-mono text-mono-md"
              value={repositoryUrl}
              onChange={(event) => setRepositoryUrl(event.target.value)}
            />
          </label>
          <label className="flex flex-col gap-2 rounded border-2 border-dashed border-outline-variant bg-surface-container-low p-5 text-center text-label-md">
            Attach files — maximum 10 MB per file
            <input
              type="file"
              multiple
              accept={acceptedExtensions}
              onChange={(event) =>
                setFiles(Array.from(event.target.files ?? []))
              }
              className="block w-full text-body-sm"
            />
            {files.length > 0 && (
              <span className="text-body-sm text-on-surface-variant">
                {files.map((file) => file.name).join(", ")}
              </span>
            )}
          </label>
          <label className="flex flex-col gap-2 text-label-md">
            Time spent (minutes, optional)
            <input
              type="number"
              min="0"
              className="min-h-10 rounded border border-outline-variant px-3"
              value={Math.floor(seconds / 60)}
              onChange={(event) =>
                setSeconds(Math.max(0, Number(event.target.value)) * 60)
              }
            />
          </label>
          {authRequired && (
            <p className="text-body-sm text-warning">
              Sign in to view your history and submit work.{" "}
              <Link to="/login" className="font-semibold underline">
                Sign in
              </Link>
            </p>
          )}
          {error && (
            <p className="text-body-sm text-error" role="alert">
              {error}
            </p>
          )}
          {message && (
            <p className="text-body-sm text-tertiary" role="status">
              {message}
            </p>
          )}
          <div className="flex justify-end gap-3">
            <Button
              variant="secondary"
              disabled={saving || authRequired}
              onClick={() => void submit("draft")}
            >
              Save draft
            </Button>
            <Button
              disabled={saving || authRequired}
              onClick={() => void submit("submitted")}
            >
              {saving ? "Saving…" : "Submit activity"}
            </Button>
          </div>
        </Card>
      </main>
      <aside className="flex flex-col gap-4">
        <Card className="flex flex-col gap-3 p-5">
          <h2 className="font-title text-title-lg">Submission status</h2>
          <div className="flex justify-between border-b border-outline-variant py-2 text-body-sm">
            <span className="text-on-surface-variant">Status</span>
            <Badge tone={latest?.status === "graded" ? "success" : "primary"}>
              {latest?.status ?? "Not submitted"}
            </Badge>
          </div>
          <div className="flex justify-between border-b border-outline-variant py-2 text-body-sm">
            <span className="text-on-surface-variant">Grade</span>
            <span>
              {latest?.score ?? "—"} / {activity.maximum_marks}
            </span>
          </div>
          <div className="flex justify-between py-2 text-body-sm">
            <span className="text-on-surface-variant">Attempts</span>
            <span>
              {submissions.length}
              {activity.maximum_attempts
                ? ` of ${activity.maximum_attempts}`
                : ""}
            </span>
          </div>
        </Card>
        <Card className="p-5">
          <h2 className="font-title text-title-lg">Instructor feedback</h2>
          <p className="mt-2 whitespace-pre-wrap text-body-sm text-on-surface-variant">
            {latest?.feedback ||
              "Feedback appears after the submission is reviewed."}
          </p>
        </Card>
        {submissions.length > 0 && (
          <Card className="p-5">
            <h2 className="font-title text-title-lg">Submission history</h2>
            <ol className="mt-3 flex flex-col gap-3">
              {submissions.map((submission) => (
                <li
                  key={submission.id}
                  className="border-t border-outline-variant pt-3 text-body-sm"
                >
                  <p className="font-semibold">
                    Attempt {submission.attempt_number} · {submission.status}
                  </p>
                  <p className="text-on-surface-variant">
                    {submission.submitted_at
                      ? new Date(submission.submitted_at).toLocaleString()
                      : "Draft"}
                  </p>
                  {submission.files.map((file) => (
                    <a
                      key={file.id}
                      href={file.download_url}
                      className="mt-1 block text-primary underline"
                    >
                      {file.original_name}
                    </a>
                  ))}
                </li>
              ))}
            </ol>
          </Card>
        )}
      </aside>
    </div>
  );
}
