import { useEffect, useState } from "react";

import { Card } from "../components/Card";
import { ProgressBar } from "../components/ProgressBar";
import { LoadingState } from "../components/States";
import { useCurrentSession } from "../hooks/useCurrentSession";
import { getLearnerAnalytics, type LearnerAnalytics } from "../services/personalService";

export function LearnerAnalyticsPage() {
  const { session, isLoading: sessionLoading } = useCurrentSession();
  const [data, setData] = useState<LearnerAnalytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (sessionLoading || !session?.authenticated) return;
    let active = true;
    getLearnerAnalytics()
      .then((response) => active && setData(response))
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load analytics"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [sessionLoading, session]);

  if (sessionLoading || (session?.authenticated && loading)) return <LoadingState label="Loading learning analytics" />;
  if (!session?.authenticated) return <Card className="p-5" role="alert"><h1 className="font-headline text-headline-lg font-bold">Progress & analytics</h1><p className="mt-2">Sign in to view learner analytics.</p></Card>;

  return (
    <div className="flex flex-col gap-6">
      <header><p className="text-label-md uppercase tracking-wide text-primary">Learning overview</p><h1 className="font-headline text-headline-lg font-bold">Progress & analytics</h1></header>
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {data && <>
        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <Metric label="Learning time" value={data.time.data_available ? `${Math.floor(data.time.time_spent_seconds / 3600)}h ${Math.floor((data.time.time_spent_seconds % 3600) / 60)}m` : "No data"} />
          <Metric label="Courses" value={`${data.completion.courses_completed} / ${data.completion.courses_tracked}`} />
          <Metric label="Quiz attempts" value={data.quiz_performance.data_available ? data.quiz_performance.attempts : "No data"} />
          <Metric label="Active days (30)" value={data.consistency.data_available ? data.consistency.active_days_30 : "No data"} />
        </section>
        <div className="grid gap-4 lg:grid-cols-2">
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Quiz performance</h2>
            {data.quiz_performance.data_available ? <><p className="mt-3 text-body-md">Average score: {data.quiz_performance.average_score ?? "Unavailable"} / {data.quiz_performance.average_maximum_marks ?? "Unavailable"}</p><p className="mt-1 text-body-sm text-on-surface-variant">{data.quiz_performance.passed} passed attempt(s)</p></> : <p className="mt-3 text-body-md text-on-surface-variant">No quiz attempts are recorded. No-data is not the same as a 0% score.</p>}
          </Card>
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Assignment results</h2>
            {data.assignment_results.data_available ? <><p className="mt-3 text-body-md">{data.assignment_results.submissions} submission(s)</p><p className="mt-1 text-body-sm text-on-surface-variant">{data.assignment_results.graded} graded</p></> : <p className="mt-3 text-body-md text-on-surface-variant">No assignment or project submissions are recorded.</p>}
          </Card>
        </div>
        <Card className="p-5">
          <h2 className="font-headline text-headline-sm">Progress over time</h2>
          {data.progress_over_time.length ? <ul className="mt-4 flex flex-col gap-3">{data.progress_over_time.map((day) => <li key={day.date}><div className="mb-1 flex justify-between text-body-sm"><span>{day.date}</span><span>{day.updates} update(s)</span></div><ProgressBar value={Math.min(100, day.updates * 10)} /></li>)}</ul> : <p className="mt-3 text-body-md text-on-surface-variant">No progress history is available yet.</p>}
        </Card>
      </>}
    </div>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return <Card className="p-5"><p className="text-label-md text-on-surface-variant">{label}</p><p className="mt-2 font-headline text-headline-md font-bold">{value}</p></Card>;
}
