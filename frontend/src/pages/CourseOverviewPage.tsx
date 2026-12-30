import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Accordion } from "../components/Accordion";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { ActivityLinks } from "../components/ActivityLinks";
import { TargetProgressCard } from "../components/TargetProgressCard";
import { EmptyState, LoadingState } from "../components/States";
import { getCourse } from "../services/courseService";
import type { CourseDetail } from "../types/course";
import courseImage from "../assets/shared/course-web.png";
import { useCurrentSession } from "../hooks/useCurrentSession";
import { createBookmark } from "../services/personalService";

export function CourseOverviewPage() {
  const { courseId } = useParams();
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { session } = useCurrentSession();
  const [bookmarkMessage, setBookmarkMessage] = useState("");

  useEffect(() => {
    if (!courseId) return;
    let active = true;
    setLoading(true);
    getCourse(courseId)
      .then((data) => active && setCourse(data))
      .catch(
        (requestError: unknown) =>
          active &&
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Unable to load this course",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [courseId]);

  if (loading) return <LoadingState label="Loading course" />;
  if (error)
    return (
      <Card
        className="border-error bg-error-container p-4 text-on-error-container"
        role="alert"
      >
        {error}
      </Card>
    );
  if (!course)
    return (
      <EmptyState
        title="Course not found"
        description="The requested course is not available."
      />
    );

  const lessonCount = course.sections.reduce(
    (count, section) =>
      count +
      section.topics.reduce(
        (topicCount, topic) => topicCount + topic.lessons.length,
        0,
      ),
    0,
  );

  return (
    <div className="flex flex-col gap-6">
      <Card className="overflow-hidden">
        <div className="grid md:grid-cols-[240px_1fr]">
          <img
            src={course.thumbnail_url ?? course.thumbnail ?? courseImage}
            alt=""
            className="h-48 w-full object-cover md:h-full"
          />
          <div className="p-6">
            <Badge tone="primary">{course.difficulty}</Badge>
            <h1 className="mt-2 font-headline text-headline-lg font-bold">
              {course.title}
            </h1>
            <p className="mt-2 max-w-prose text-body-md text-on-surface-variant">
              {course.description}
            </p>
            <div className="mt-4 flex flex-wrap gap-6 text-body-sm">
              <span>
                <strong>Duration:</strong> {course.estimated_duration} min
              </span>
              <span>
                <strong>Lessons:</strong> {lessonCount}
              </span>
            </div>
            {session?.authenticated && (
              <div className="mt-4">
                <Button
                  variant="secondary"
                  onClick={async () => {
                    await createBookmark("course", course.id);
                    setBookmarkMessage("Course bookmarked.");
                  }}
                >
                  Bookmark course
                </Button>
                {bookmarkMessage && (
                  <p className="mt-2 text-body-sm text-tertiary" role="status">
                    {bookmarkMessage}
                  </p>
                )}
              </div>
            )}
          </div>
        </div>
      </Card>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="flex flex-col gap-6 lg:col-span-8">
          <Card className="p-5">
            <h2 className="font-headline text-headline-md">
              Learning objectives
            </h2>
            <ul className="mt-3 list-disc space-y-2 pl-5 text-body-md text-on-surface-variant">
              {course.learning_objectives.map((objective) => (
                <li key={objective}>{objective}</li>
              ))}
            </ul>
          </Card>

          <Card className="p-5">
            <div className="mb-4">
              <h2 className="font-headline text-headline-md">
                Course curriculum
              </h2>
            </div>
            <TargetProgressCard
              targetType="course"
              targetId={course.id}
              title={course.title}
            />
            <ActivityLinks activities={course.activities} />
            <div className="mt-4">
              <Accordion
                items={course.sections.map((section) => ({
                  title: section.title,
                  defaultOpen: section.display_order === 1,
                  content: (
                    <div className="flex flex-col gap-3">
                      {section.topics.map((topic) => (
                        <div key={topic.id}>
                          <h3 className="mb-2 text-title-md font-semibold">
                            {topic.title}
                          </h3>
                          <div className="divide-y divide-surface-container-high">
                            {topic.lessons.map((lesson) => (
                              <div key={lesson.id} className="py-2">
                                <Link
                                  to={`/lessons/${lesson.id}`}
                                  className="flex items-center justify-between rounded py-1 hover:bg-surface-container-low"
                                >
                                  <span className="flex items-center gap-2 text-body-md">
                                    <span
                                      className="material-symbols-outlined text-[16px] text-outline"
                                      aria-hidden="true"
                                    >
                                      article
                                    </span>
                                    {lesson.title}
                                  </span>
                                  <span className="font-mono text-mono-sm text-on-surface-variant">
                                    {lesson.duration}m
                                  </span>
                                </Link>
                                <ActivityLinks activities={lesson.activities} />
                              </div>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  ),
                }))}
              />
            </div>
          </Card>
        </div>

        <aside className="lg:col-span-4">
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Course resources</h2>
            {course.resources.length === 0 ? (
              <p className="mt-2 text-body-sm text-on-surface-variant">
                No course resources yet.
              </p>
            ) : (
              <div className="mt-3 flex flex-col gap-2">
                {course.resources.map((resource) => (
                  <a
                    key={resource.id}
                    href={
                      resource.external_url ||
                      resource.file_url ||
                      resource.file ||
                      undefined
                    }
                    target="_blank"
                    rel="noreferrer"
                    className="rounded border border-outline-variant p-3 text-body-sm text-primary hover:bg-primary-tint"
                  >
                    {resource.title}
                  </a>
                ))}
              </div>
            )}
            {course.sections[0]?.topics[0]?.lessons[0] && (
              <Button
                className="mt-5 w-full"
                onClick={() => {
                  window.location.assign(
                    `/lessons/${course.sections[0].topics[0].lessons[0].id}`,
                  );
                }}
              >
                Start course
              </Button>
            )}
          </Card>
        </aside>
      </div>
    </div>
  );
}
