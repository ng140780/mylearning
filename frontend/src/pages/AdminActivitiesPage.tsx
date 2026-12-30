import { useEffect, useState } from "react";

import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Input, Select } from "../components/FormControls";
import { StaffOnly } from "../components/StaffOnly";
import { EmptyState, LoadingState } from "../components/States";
import { getJson, requestJson } from "../services/apiClient";

interface ActivityItem {
  id: number;
  title: string;
  slug: string;
  activity_type: "quiz" | "assignment" | "project" | "assessment";
  publication_status: "draft" | "published" | "archived";
  description: string;
  instructions: string;
  maximum_marks: string;
}

export function AdminActivitiesPage() {
  return <StaffOnly><AdminActivitiesContent /></StaffOnly>;
}

function AdminActivitiesContent() {
  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [title, setTitle] = useState("");
  const [type, setType] = useState<ActivityItem["activity_type"]>("assignment");

  async function reload() {
    const data = await getJson<{ count: number; results: ActivityItem[] }>(
      "/api/activities/",
    );
    setActivities(data.results);
  }

  useEffect(() => {
    let active = true;
    reload()
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load activities"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, []);

  async function createActivity() {
    if (!title.trim()) return;
    try {
      await requestJson<ActivityItem>("/api/activities/", "POST", {
        title,
        activity_type: type,
        description: "",
        instructions: "",
        publication_status: "draft",
        maximum_marks: type === "assessment" ? "100" : "10",
        completion_requirements: {},
        requirements: [],
        maximum_attempts: 0,
        allow_late_submission: false,
        placements: [],
      });
      setTitle("");
      setMessage("Activity created.");
      await reload();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to create activity");
    }
  }

  async function publish(activity: ActivityItem) {
    try {
      await requestJson(
        `/api/activities/${activity.slug}/publish/`,
        "POST",
      );
      setMessage("Activity published.");
      await reload();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to publish activity");
    }
  }

  async function archive(activity: ActivityItem) {
    await requestJson(
      `/api/activities/${activity.slug}/archive/`,
      "POST",
    );
    setMessage("Activity archived.");
    await reload();
  }

  async function duplicate(activity: ActivityItem) {
    await requestJson(
      `/api/activities/${activity.slug}/duplicate/`,
      "POST",
    );
    setMessage("Activity duplicated.");
    await reload();
  }

  return (
    <div className="flex flex-col gap-6">
      <header><p className="text-label-md uppercase tracking-wide text-primary">Administration</p><h1 className="font-headline text-headline-lg font-bold">Quizzes & activities</h1></header>
      <Card className="grid gap-3 p-4 md:grid-cols-[1fr_180px_auto]">
        <Input aria-label="New activity title" placeholder="New activity title" value={title} onChange={(event) => setTitle(event.target.value)} />
        <Select aria-label="New activity type" value={type} onChange={(event) => setType(event.target.value as ActivityItem["activity_type"])}><option value="quiz">Quiz</option><option value="assignment">Assignment</option><option value="project">Project</option><option value="assessment">Assessment</option></Select>
        <Button onClick={createActivity}>Create</Button>
      </Card>
      {loading && <LoadingState label="Loading activities" />}
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {message && <Card className="p-3" role="status">{message}</Card>}
      {!loading && activities.length === 0 && <EmptyState title="No activities" description="Create a quiz, assignment, project or assessment." />}
      {!loading && activities.length > 0 && (
        <section className="grid gap-3 md:grid-cols-2">
          {activities.map((activity) => (
            <Card key={activity.id} className="flex flex-col gap-3 p-5">
              <div className="flex items-start justify-between gap-3"><div><h2 className="font-headline text-headline-sm">{activity.title}</h2><p className="mt-1 text-body-sm text-on-surface-variant">{activity.activity_type}</p></div><Badge tone={activity.publication_status === "published" ? "success" : "neutral"}>{activity.publication_status}</Badge></div>
              <div className="flex flex-wrap gap-2"><Button onClick={() => publish(activity)}>Publish</Button><Button variant="secondary" onClick={() => duplicate(activity)}>Duplicate</Button><Button variant="secondary" onClick={() => archive(activity)}>Archive</Button></div>
            </Card>
          ))}
        </section>
      )}
    </div>
  );
}
