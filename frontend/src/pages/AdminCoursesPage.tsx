import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Input } from "../components/FormControls";
import { StaffOnly } from "../components/StaffOnly";
import { EmptyState, LoadingState } from "../components/States";
import {
  createCourse,
  getAuthoringCourses,
} from "../services/authoringService";
import type { CourseListItem } from "../types/course";

export function AdminCoursesPage() {
  return <StaffOnly><AdminCoursesContent /></StaffOnly>;
}

function AdminCoursesContent() {
  const [courses, setCourses] = useState<CourseListItem[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [title, setTitle] = useState("");

  useEffect(() => {
    let active = true;
    setLoading(true);
    getAuthoringCourses(search)
      .then((data) => active && setCourses(data.results))
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load courses"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [search]);

  async function addCourse() {
    if (!title.trim()) return;
    try {
      await createCourse({
        title,
        description: "",
        short_description: "",
        difficulty: "beginner",
        learning_objectives: [],
        estimated_duration: 30,
        publication_status: "draft",
      });
      setTitle("");
      setSearch("");
      setLoading(true);
      const data = await getAuthoringCourses("");
      setCourses(data.results);
      setLoading(false);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to create course");
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">Administration</p>
        <h1 className="font-headline text-headline-lg font-bold">Courses & curriculum</h1>
      </header>
      <Card className="grid gap-3 p-4 md:grid-cols-[1fr_auto]">
        <Input aria-label="Search courses" type="search" placeholder="Search courses" value={search} onChange={(event) => setSearch(event.target.value)} />
        <div className="flex gap-2"><Input aria-label="New course title" placeholder="New course title" value={title} onChange={(event) => setTitle(event.target.value)} /><Button onClick={addCourse}>Create</Button></div>
      </Card>
      {loading && <LoadingState label="Loading courses" />}
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {!loading && !error && courses.length === 0 && <EmptyState title="No courses found" description="Create a course or change the search." />}
      {!loading && courses.length > 0 && (
        <section className="grid gap-3 md:grid-cols-2">
          {courses.map((course) => (
            <Card key={course.id} className="flex items-start justify-between gap-3 p-5">
              <div><h2 className="font-headline text-headline-sm">{course.title}</h2><p className="mt-1 text-body-sm text-on-surface-variant">{course.short_description || "No short description."}</p><Badge tone={course.publication_status === "published" ? "success" : "neutral"}>{course.publication_status}</Badge></div>
              <Link to={`/admin/courses/${course.slug}`} className="rounded px-3 py-2 text-label-md font-semibold text-primary hover:bg-primary-tint">Edit</Link>
            </Card>
          ))}
        </section>
      )}
    </div>
  );
}
