import { useEffect, useState } from "react";

import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Input, Select, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { useCurrentSession } from "../hooks/useCurrentSession";
import { createScheduleItem, deleteScheduleItem, getSchedule, updateScheduleItem, type ScheduleItem } from "../services/personalService";

export function PlannerPage() {
  const { session, isLoading: sessionLoading } = useCurrentSession();
  const [items, setItems] = useState<ScheduleItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [showOverdue, setShowOverdue] = useState(false);
  const [error, setError] = useState("");
  const [title, setTitle] = useState("");
  const [date, setDate] = useState("");
  const [notes, setNotes] = useState("");

  useEffect(() => {
    if (sessionLoading || !session?.authenticated) return;
    let active = true;
    getSchedule(showOverdue)
      .then((response) => active && setItems(response.results))
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load schedule"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [showOverdue, sessionLoading, session]);

  async function add() {
    if (!title || !date) return;
    try {
      const item = await createScheduleItem({ title, notes, target_date: date, planned_minutes: 30, status: "planned" });
      setItems((current) => [...current, item].sort((a, b) => a.target_date.localeCompare(b.target_date)));
      setTitle(""); setDate(""); setNotes("");
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to add schedule item"); }
  }

  async function changeStatus(item: ScheduleItem, status: ScheduleItem["status"]) {
    const updated = await updateScheduleItem(item.id, { status });
    setItems((current) => current.map((entry) => entry.id === item.id ? updated : entry));
  }

  async function reschedule(item: ScheduleItem, targetDate: string) {
    const updated = await updateScheduleItem(item.id, { target_date: targetDate });
    setItems((current) => current.map((entry) => entry.id === item.id ? updated : entry));
  }

  async function remove(id: number) {
    await deleteScheduleItem(id);
    setItems((current) => current.filter((item) => item.id !== id));
  }

  return (
    <div className="flex flex-col gap-6">
      <header><p className="text-label-md uppercase tracking-wide text-primary">Personal learning</p><h1 className="font-headline text-headline-lg font-bold">Learning planner</h1></header>
      {!sessionLoading && !session?.authenticated && <Card className="p-5" role="alert">Sign in to create and manage a personal learning schedule.</Card>}
      {session?.authenticated && <>
        <Card className="grid gap-3 p-5 md:grid-cols-2">
          <Input aria-label="Task title" placeholder="Task title" value={title} onChange={(event) => setTitle(event.target.value)} />
          <Input aria-label="Target completion date" type="date" value={date} onChange={(event) => setDate(event.target.value)} />
          <Textarea aria-label="Schedule notes" className="md:col-span-2" placeholder="Notes" value={notes} onChange={(event) => setNotes(event.target.value)} />
          <div className="flex gap-2 md:col-span-2"><Button onClick={add}>Add task</Button><Button variant="secondary" onClick={() => setShowOverdue((value) => !value)}>{showOverdue ? "Show all" : "Show overdue"}</Button></div>
        </Card>
        {loading && <LoadingState label="Loading learning schedule" />}
        {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
        {!loading && !error && items.length === 0 && <EmptyState title="No planned tasks" description="Add a task and target completion date to build your learning plan." />}
        {!loading && items.length > 0 && <section className="grid gap-3">{items.map((item) => (
          <Card key={item.id} className="grid gap-3 p-5 md:grid-cols-[1fr_180px_180px_auto] md:items-end">
            <div><h2 className="font-headline text-headline-sm">{item.title}</h2>{item.notes && <p className="mt-1 text-body-sm text-on-surface-variant">{item.notes}</p>}</div>
            <Input aria-label={`Reschedule ${item.title}`} type="date" value={item.target_date} onChange={(event) => reschedule(item, event.target.value)} />
            <Select aria-label={`Status for ${item.title}`} value={item.status} onChange={(event) => changeStatus(item, event.target.value as ScheduleItem["status"])}><option value="planned">Planned</option><option value="in_progress">In progress</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></Select>
            <div className="flex items-center gap-2"><Badge tone={item.status === "completed" ? "success" : "neutral"}>{item.status.replace("_", " ")}</Badge><Button variant="secondary" onClick={() => remove(item.id)}>Delete</Button></div>
          </Card>
        ))}</section>}
      </>}
    </div>
  );
}
