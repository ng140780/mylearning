import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { Input, Select } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { getCourses } from "../services/courseService";
import type { CourseCatalogueFilters } from "../services/courseService";
import type { CourseListItem, PaginatedResponse } from "../types/course";
import courseImage from "../assets/shared/course-web.png";

export function CourseCataloguePage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [courses, setCourses] =
    useState<PaginatedResponse<CourseListItem> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const search = searchParams.get("search") ?? "";
  const difficulty =
    (searchParams.get("difficulty") as CourseCatalogueFilters["difficulty"]) ??
    "all";

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    getCourses({ search, difficulty })
      .then((data) => active && setCourses(data))
      .catch(
        (requestError: unknown) =>
          active &&
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Unable to load courses",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [search, difficulty]);

  function updateSearch(value: string) {
    const next = new URLSearchParams(searchParams);
    if (value) next.set("search", value);
    else next.delete("search");
    setSearchParams(next);
  }

  function updateDifficulty(value: string) {
    const next = new URLSearchParams(searchParams);
    if (value === "all") next.delete("difficulty");
    else next.set("difficulty", value);
    setSearchParams(next);
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-1">
        <h1 className="font-headline text-headline-lg font-bold">
          Course catalogue
        </h1>
        <p className="text-body-md text-on-surface-variant">
          Independent, reusable courses across academic programmes and personal
          learning pathways.
        </p>
      </div>

      <Card className="flex flex-col gap-4 p-4 lg:flex-row lg:items-center">
        <label className="relative flex-1 lg:max-w-md">
          <span className="sr-only">Search courses</span>
          <span
            className="material-symbols-outlined pointer-events-none absolute left-3 top-2.5 text-[18px] text-outline"
            aria-hidden="true"
          >
            search
          </span>
          <Input
            type="search"
            aria-label="Search courses"
            value={search}
            onChange={(event) => updateSearch(event.target.value)}
            placeholder="Filter by title, topic, or instructor..."
            className="bg-surface-container-low pl-9"
          />
        </label>
        <Select
          aria-label="Filter by difficulty"
          value={difficulty}
          onChange={(event) => updateDifficulty(event.target.value)}
          className="lg:w-48"
        >
          <option value="all">All levels</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </Select>
      </Card>

      {loading && <LoadingState label="Loading courses" />}
      {error && (
        <Card
          className="border-error bg-error-container p-4 text-on-error-container"
          role="alert"
        >
          {error}
        </Card>
      )}
      {!loading && !error && courses?.results.length === 0 && (
        <EmptyState
          title="No courses found"
          description="Try a different search or difficulty filter."
        />
      )}
      {!loading && !error && courses && courses.results.length > 0 && (
        <>
          <p className="text-label-md text-on-surface-variant">
            Showing {courses.results.length} of {courses.count} courses
          </p>
          <section className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3">
            {courses.results.map((course) => (
              <CourseCard key={course.id} course={course} />
            ))}
          </section>
        </>
      )}
    </div>
  );
}

function CourseCard({ course }: { course: CourseListItem }) {
  return (
    <Card interactive className="flex h-full flex-col overflow-hidden">
      <img
        src={course.thumbnail ?? courseImage}
        alt=""
        className="h-40 w-full object-cover"
      />
      <div className="flex flex-1 flex-col gap-3 p-4">
        <div className="flex items-start justify-between gap-2">
          <h2 className="font-headline text-headline-sm font-semibold">
            {course.title}
          </h2>
          <Badge tone="primary">{course.difficulty}</Badge>
        </div>
        <p className="flex-1 text-body-md text-on-surface-variant">
          {course.short_description}
        </p>
        <div className="flex items-center justify-between border-t border-outline-variant pt-3">
          <span className="font-mono text-mono-sm text-on-surface-variant">
            {course.estimated_duration} min
          </span>
          <Link
            to={`/courses/${course.slug}`}
            className="rounded px-3 py-2 text-label-md font-medium text-primary hover:bg-primary-tint"
          >
            View course
          </Link>
        </div>
      </div>
    </Card>
  );
}
