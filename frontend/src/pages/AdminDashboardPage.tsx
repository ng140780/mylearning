import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { StaffOnly } from "../components/StaffOnly";
import { LoadingState } from "../components/States";
import {
  getAdministrationDashboard,
  type AdministrationDashboard,
} from "../services/authoringService";

export function AdminDashboardPage() {
  return (
    <StaffOnly>
      <AdminDashboardContent />
    </StaffOnly>
  );
}

function AdminDashboardContent() {
  const [dashboard, setDashboard] = useState<AdministrationDashboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getAdministrationDashboard()
      .then((data) => active && setDashboard(data))
      .catch((cause) =>
        active &&
        setError(cause instanceof Error ? cause.message : "Unable to load administration"),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, []);

  if (loading) return <LoadingState label="Loading administration" />;
  if (error)
    return (
      <Card className="border-error bg-error-container p-5" role="alert">
        {error}
      </Card>
    );

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">Administration</p>
        <h1 className="font-headline text-headline-lg font-bold">Content management</h1>
      </header>
      {dashboard && (
        <>
          <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            <Metric label="Courses" value={dashboard.totals.courses} />
            <Metric label="Lessons" value={dashboard.totals.lessons} />
            <Metric label="Resources" value={dashboard.totals.resources} />
            <Metric label="Pathways" value={dashboard.totals.pathways} />
            <Metric label="Programme" value={dashboard.totals.programmes} />
            <Metric label="Activities" value={dashboard.totals.activities} />
          </section>
          <section className="grid gap-4 lg:grid-cols-3">
            <Card className="p-5"><h2 className="font-headline text-headline-sm">Draft</h2><p className="mt-2 text-headline-md font-bold">{dashboard.publication.draft}</p></Card>
            <Card className="p-5"><h2 className="font-headline text-headline-sm">Published</h2><p className="mt-2 text-headline-md font-bold">{dashboard.publication.published}</p></Card>
            <Card className="p-5"><h2 className="font-headline text-headline-sm">Archived</h2><p className="mt-2 text-headline-md font-bold">{dashboard.publication.archived}</p></Card>
          </section>
          <div className="grid gap-4 lg:grid-cols-2">
            <Card className="p-5">
              <h2 className="font-headline text-headline-sm">Manage content</h2>
              <div className="mt-4 grid gap-2 sm:grid-cols-2">
                <Link className="rounded border border-outline-variant px-4 py-3 font-semibold hover:border-primary" to="/admin/courses">Courses & curriculum</Link>
                <Link className="rounded border border-outline-variant px-4 py-3 font-semibold hover:border-primary" to="/resources">Resources</Link>
                <Link className="rounded border border-outline-variant px-4 py-3 font-semibold hover:border-primary" to="/pathways">Learning pathways</Link>
                <Link className="rounded border border-outline-variant px-4 py-3 font-semibold hover:border-primary" to="/programmes">Academic programmes</Link>
                <Link className="rounded border border-outline-variant px-4 py-3 font-semibold hover:border-primary" to="/admin/activities">Quizzes & activities</Link>
                <Link className="rounded border border-outline-variant px-4 py-3 font-semibold hover:border-primary" to="/admin/ai">AI content generation</Link>
              </div>
            </Card>
            <Card className="p-5">
              <h2 className="font-headline text-headline-sm">Content requiring attention</h2>
              <Attention title="Courses" items={dashboard.attention.courses} />
              <Attention title="Lessons" items={dashboard.attention.lessons} />
              <Attention title="Quizzes" items={dashboard.attention.quizzes} />
            </Card>
          </div>
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Recently edited</h2>
            {dashboard.recent.length ? (
              <ul className="mt-3 divide-y divide-surface-container-high">
                {dashboard.recent.map((item) => (
                  <li key={`${item.type}-${item.id}`} className="flex items-center justify-between gap-3 py-3">
                    <span><Badge tone="neutral">{item.type}</Badge> <span className="ml-2">{item.title}</span></span>
                    <span className="text-body-sm text-on-surface-variant">{new Date(item.updated_at).toLocaleDateString()}</span>
                  </li>
                ))}
              </ul>
            ) : <p className="mt-3 text-body-md text-on-surface-variant">No recent edits.</p>}
          </Card>
        </>
      )}
    </div>
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return <Card className="p-5"><p className="text-label-md text-on-surface-variant">{label}</p><p className="mt-2 text-headline-md font-bold">{value}</p></Card>;
}

function Attention({ title, items }: { title: string; items: Array<{ id: number; title: string; issues: string[] }> }) {
  return (
    <div className="mt-3">
      <h3 className="text-label-lg font-semibold">{title}</h3>
      {items.length ? <ul className="mt-1 list-disc pl-5 text-body-sm">{items.slice(0, 5).map((item) => <li key={item.id}>{item.title}: {item.issues.join(", ")}</li>)}</ul> : <p className="mt-1 text-body-sm text-on-surface-variant">No issues found.</p>}
    </div>
  );
}
