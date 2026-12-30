import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { LoadingState } from "../components/States";
import { ProgressBar } from "../components/ProgressBar";
import { getPersonalDashboard, type PersonalDashboard } from "../services/personalService";
import { useCurrentSession } from "../hooks/useCurrentSession";

export function PersonalDashboardPage() {
  const { session, isLoading: sessionLoading } = useCurrentSession();
  const [data, setData] = useState<PersonalDashboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (sessionLoading || !session?.authenticated) return;
    let active = true;
    getPersonalDashboard()
      .then((response) => active && setData(response))
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load dashboard"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [sessionLoading, session]);

  if (sessionLoading || (session?.authenticated && loading)) {
    return <LoadingState label="Loading personalised learning dashboard" />;
  }
  if (!session?.authenticated) {
    return (
      <Card className="p-5" role="alert">
        <h1 className="font-headline text-headline-lg font-bold">Dashboard</h1>
        <p className="mt-2 text-body-md">Sign in to view your personalised learning dashboard.</p>
        <Link className="mt-3 inline-block font-semibold text-primary underline" to="/login">Sign in</Link>
      </Card>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">Personal learning</p>
        <h1 className="font-headline text-headline-lg font-bold">Dashboard</h1>
      </header>
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {data && (
        <>
          <section className="grid gap-4 sm:grid-cols-3">
            <Card className="p-5"><p className="text-label-md text-on-surface-variant">Overdue tasks</p><p className="mt-2 text-headline-md font-bold">{data.overdue_count}</p></Card>
            <Card className="p-5"><p className="text-label-md text-on-surface-variant">Active courses</p><p className="mt-2 text-headline-md font-bold">{data.courses.length}</p></Card>
            <Card className="p-5"><p className="text-label-md text-on-surface-variant">Upcoming tasks</p><p className="mt-2 text-headline-md font-bold">{data.upcoming.length}</p></Card>
          </section>

          <Card className="p-5">
            <div className="flex items-center justify-between"><h2 className="font-headline text-headline-sm">Resume learning</h2><Link className="text-primary underline" to="/learning">My learning</Link></div>
            {data.courses.length ? <div className="mt-4 flex flex-col gap-4">{data.courses.map((item) => (
              <div key={item.id}>
                <div className="mb-1 flex justify-between"><span>{item.href ? <Link className="font-semibold hover:text-primary" to={item.href}>{item.title}</Link> : item.title}</span><span>{Math.round(Number(item.completion_percent))}%</span></div>
                <ProgressBar value={Number(item.completion_percent)} />
              </div>
            ))}</div> : <p className="mt-3 text-body-md text-on-surface-variant">No course progress has been recorded yet.</p>}
          </Card>

          <div className="grid gap-4 lg:grid-cols-2">
            <Card className="p-5">
              <h2 className="font-headline text-headline-sm">Upcoming schedule</h2>
              {data.upcoming.length ? <ul className="mt-3 divide-y divide-surface-container-high">{data.upcoming.map((item) => <li key={item.id} className="flex justify-between gap-3 py-3"><span>{item.title}</span><Badge tone={item.overdue ? "warning" : "neutral"}>{item.target_date}</Badge></li>)}</ul> : <p className="mt-3 text-body-md text-on-surface-variant">No upcoming tasks.</p>}
            </Card>
            <Card className="p-5">
              <h2 className="font-headline text-headline-sm">Unfinished activities</h2>
              {data.unfinished_activities.length ? <ul className="mt-3 divide-y divide-surface-container-high">{data.unfinished_activities.slice(0, 5).map((item) => <li key={item.id} className="py-3"><Link className="hover:text-primary" to={item.activity_type === "quiz" ? `/quizzes/${item.slug}` : item.activity_type === "assessment" ? `/assessments/${item.id}` : `/assignments/${item.slug}`}>{item.title}</Link></li>)}</ul> : <p className="mt-3 text-body-md text-on-surface-variant">No unfinished activities found.</p>}
            </Card>
          </div>

          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Recent learning activity</h2>
            {data.recent_activity.length ? <ul className="mt-3 divide-y divide-surface-container-high">{data.recent_activity.map((item) => <li key={item.id} className="flex flex-wrap justify-between gap-2 py-3"><span>{item.title}</span><Badge tone={item.status === "completed" ? "success" : "neutral"}>{item.status.replace("_", " ")}</Badge></li>)}</ul> : <p className="mt-3 text-body-md text-on-surface-variant">No learning activity yet.</p>}
          </Card>
        </>
      )}
    </div>
  );
}
