import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Accordion } from "../components/Accordion";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { ActivityLinks } from "../components/ActivityLinks";
import { EmptyState, LoadingState } from "../components/States";
import { getCourse, getLesson } from "../services/courseService";
import { setLessonProgress } from "../services/activityService";
import { ApiError } from "../services/apiClient";
import type { CourseDetail, Lesson } from "../types/course";
import { Textarea, Input } from "../components/FormControls";
import { useCurrentSession } from "../hooks/useCurrentSession";
import { createBookmark, createNote } from "../services/personalService";

export function LessonPlayerPage() {
  const { lessonId } = useParams();
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [mode, setMode] = useState<"video" | "reading">("reading");
  const [completionError, setCompletionError] = useState("");
  const [completionMessage, setCompletionMessage] = useState("");
  const [completionNeedsSignIn, setCompletionNeedsSignIn] = useState(false);
  const [savingCompletion, setSavingCompletion] = useState(false);
  const lessonOpenedAt = useRef<number | null>(null);
  const { session } = useCurrentSession();
  const [noteTitle, setNoteTitle] = useState("");
  const [noteBody, setNoteBody] = useState("");
  const [noteMessage, setNoteMessage] = useState("");

  useEffect(() => {
    if (!lessonId) return;
    let active = true;
    setLoading(true);
    setError(null);
    getLesson(lessonId)
      .then(async (lessonData) => {
        if (!active) return;
        lessonOpenedAt.current = Date.now();
        setLesson(lessonData);
        setMode(
          lessonData.lesson_type === "video" ||
            lessonData.lesson_type === "mixed"
            ? "video"
            : "reading",
        );
        const courseData = await getCourse(lessonData.course_slug);
        if (active) setCourse(courseData);
      })
      .catch(
        (requestError: unknown) =>
          active &&
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Unable to load this lesson",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [lessonId]);

  async function completeLesson() {
    if (!lesson) return;
    setSavingCompletion(true);
    setCompletionError("");
    setCompletionMessage("");
    try {
      await setLessonProgress(
        lesson.id,
        "complete",
        Math.floor(
          (Date.now() - (lessonOpenedAt.current ?? Date.now())) / 1000,
        ),
      );
      setCompletionMessage("Lesson completed. Your progress has been saved.");
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 403) {
        setCompletionNeedsSignIn(true);
      }
      setCompletionError(
        cause instanceof Error
          ? cause.message
          : "Unable to save lesson progress.",
      );
    } finally {
      setSavingCompletion(false);
    }
  }

  if (loading) return <LoadingState label="Loading lesson" />;
  if (error)
    return (
      <Card
        className="border-error bg-error-container p-4 text-on-error-container"
        role="alert"
      >
        {error}
      </Card>
    );
  if (!lesson)
    return (
      <EmptyState
        title="Lesson not found"
        description="The requested lesson is not available."
      />
    );

  return (
    <div className="grid gap-6 xl:grid-cols-12">
      <main className="flex flex-col gap-5 xl:col-span-8">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-label-md text-primary">{lesson.section_title}</p>
            <h1 className="font-headline text-headline-md font-bold">
              {lesson.title}
            </h1>
          </div>
          {lesson.lesson_type !== "text" && (
            <div className="flex rounded bg-surface-container p-1">
              <button
                type="button"
                onClick={() => setMode("video")}
                className={`rounded px-3 py-1.5 text-label-md ${
                  mode === "video"
                    ? "bg-surface text-on-surface"
                    : "text-on-surface-variant"
                }`}
              >
                Video
              </button>
              <button
                type="button"
                onClick={() => setMode("reading")}
                className={`rounded px-3 py-1.5 text-label-md ${
                  mode === "reading"
                    ? "bg-surface text-on-surface"
                    : "text-on-surface-variant"
                }`}
              >
                Reading
              </button>
            </div>
          )}
        </div>

        {mode === "video" &&
          lesson.lesson_type !== "text" &&
          (lesson.video_url ? (
            <Card className="overflow-hidden bg-inverse-surface p-0">
              <video
                controls
                preload="metadata"
                className="aspect-video w-full bg-inverse-surface"
                src={lesson.video_url}
              >
                Your browser does not support HTML5 video.
              </video>
            </Card>
          ) : (
            <Card className="flex min-h-56 flex-col items-center justify-center bg-inverse-surface p-6 text-inverse-on-surface">
              <span
                className="material-symbols-outlined text-[48px]"
                aria-hidden="true"
              >
                play_circle
              </span>
              <p className="mt-3 text-body-md">
                Placeholder video media — no video URL configured.
              </p>
            </Card>
          ))}

        {mode === "reading" && (
          <Card className="p-5 lg:p-6">
            <StructuredLessonContent lesson={lesson} />
          </Card>
        )}

        {lesson.resources.length > 0 && (
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">Lesson resources</h2>
            <div className="mt-3 flex flex-col gap-2">
              {lesson.resources.map((resource) => (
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
                  className="text-body-md text-primary hover:underline"
                >
                  {resource.title}
                </a>
              ))}
            </div>
          </Card>
        )}
        {lesson.activities.length > 0 && (
          <Card className="p-5">
            <h2 className="font-headline text-headline-sm">
              Learning activities
            </h2>
            <ActivityLinks activities={lesson.activities} />
          </Card>
        )}
        {session?.authenticated && (
          <Card className="grid gap-3 p-5">
            <h2 className="font-headline text-headline-sm">Lesson note</h2>
            <Input
              aria-label="Lesson note title"
              placeholder="Note title"
              value={noteTitle}
              onChange={(event) => setNoteTitle(event.target.value)}
            />
            <Textarea
              aria-label="Lesson note text"
              placeholder="Write a note about this lesson"
              value={noteBody}
              onChange={(event) => setNoteBody(event.target.value)}
            />
            <div className="flex gap-2">
              <Button
                onClick={async () => {
                  if (!noteBody.trim()) return;
                  await createNote({
                    lesson: lesson.id,
                    title: noteTitle,
                    body: noteBody,
                  });
                  setNoteTitle("");
                  setNoteBody("");
                  setNoteMessage("Note saved.");
                }}
              >
                Save note
              </Button>
              <Button
                variant="secondary"
                onClick={async () => {
                  await createBookmark("lesson", lesson.id);
                  setNoteMessage("Lesson bookmarked.");
                }}
              >
                Bookmark lesson
              </Button>
            </div>
            {noteMessage && (
              <p className="text-body-sm text-tertiary" role="status">
                {noteMessage}
              </p>
            )}
          </Card>
        )}

        <Card className="flex flex-wrap items-center justify-between gap-3 p-4">
          <div>
            <h2 className="font-headline text-headline-sm">Lesson progress</h2>
            <p className="text-body-sm text-on-surface-variant">
              Mark this lesson complete to update your course progress.
            </p>
            {completionError && (
              <p className="mt-1 text-body-sm text-error" role="alert">
                {completionError}
                {completionNeedsSignIn && (
                  <>
                    {" "}
                    <Link to="/login" className="font-semibold underline">
                      Sign in
                    </Link>
                  </>
                )}
              </p>
            )}
            {completionMessage && (
              <p className="mt-1 text-body-sm text-tertiary" role="status">
                {completionMessage}
              </p>
            )}
          </div>
          <Button
            disabled={savingCompletion || Boolean(completionMessage)}
            onClick={() => void completeLesson()}
          >
            {savingCompletion
              ? "Saving…"
              : completionMessage
                ? "Completed"
                : "Mark as complete"}
          </Button>
        </Card>

        <div className="flex items-center justify-between gap-3">
          {lesson.previous_lesson_id ? (
            <Link
              to={`/lessons/${lesson.previous_lesson_id}`}
              className="flex items-center gap-2 rounded border border-outline-variant px-4 py-2 text-label-md hover:bg-surface-container-low"
            >
              <span
                className="material-symbols-outlined text-[18px]"
                aria-hidden="true"
              >
                arrow_back
              </span>
              Previous lesson
            </Link>
          ) : (
            <span />
          )}
          {lesson.next_lesson_id ? (
            <Link
              to={`/lessons/${lesson.next_lesson_id}`}
              className="flex items-center gap-2 rounded border border-outline-variant px-4 py-2 text-label-md text-primary hover:bg-primary-tint"
            >
              Next lesson
              <span
                className="material-symbols-outlined text-[18px]"
                aria-hidden="true"
              >
                arrow_forward
              </span>
            </Link>
          ) : (
            <Link
              to={`/courses/${lesson.course_slug}`}
              className="rounded border border-outline-variant px-4 py-2 text-label-md text-primary"
            >
              Back to course
            </Link>
          )}
        </div>
      </main>

      <aside className="border-t border-outline-variant bg-surface p-4 xl:col-span-4 xl:border-l xl:border-t-0">
        <div className="flex items-center justify-between border-b border-surface-container-high pb-3">
          <h2 className="font-title text-title-lg font-semibold">
            Course curriculum
          </h2>
          {course && (
            <Link
              to={`/courses/${course.slug}`}
              className="text-label-sm text-primary"
            >
              Overview
            </Link>
          )}
        </div>
        {course ? (
          <div className="mt-4">
            <Accordion
              items={course.sections.map((section) => ({
                title: section.title,
                defaultOpen: section.title === lesson.section_title,
                content: (
                  <div className="divide-y divide-surface-container-high">
                    {section.topics
                      .flatMap((topic) => topic.lessons)
                      .map((item) => (
                        <Link
                          key={item.id}
                          to={`/lessons/${item.id}`}
                          className={`flex items-center justify-between rounded px-2 py-2.5 text-body-sm ${
                            item.id === lesson.id
                              ? "bg-primary-tint font-semibold text-primary"
                              : "hover:bg-surface-container-low"
                          }`}
                        >
                          <span>{item.title}</span>
                          <span className="font-mono text-mono-sm">
                            {item.duration}m
                          </span>
                        </Link>
                      ))}
                  </div>
                ),
              }))}
            />
          </div>
        ) : (
          <LoadingState label="Loading curriculum" />
        )}
      </aside>
    </div>
  );
}

function StructuredLessonContent({ lesson }: { lesson: Lesson }) {
  if (lesson.content.length === 0) {
    return (
      <p className="text-body-md text-on-surface-variant">
        {lesson.description || "Lesson content has not been provided yet."}
      </p>
    );
  }

  return (
    <article className="flex flex-col gap-4">
      {lesson.content.map((block, index) => {
        if (block.type === "heading") {
          const HeadingTag = block.level === 3 ? "h3" : "h2";
          return (
            <HeadingTag
              key={index}
              className="font-headline text-headline-md font-semibold"
            >
              {block.text}
            </HeadingTag>
          );
        }
        if (block.type === "code") {
          return (
            <pre
              key={index}
              className="overflow-x-auto rounded border border-outline-variant bg-surface-container p-4 font-mono text-mono-md"
            >
              <code>{block.code}</code>
            </pre>
          );
        }
        if (block.type === "image") {
          return (
            <figure key={index}>
              <img
                src={block.src}
                alt={block.alt ?? ""}
                className="max-h-[420px] w-full rounded-lg object-cover"
              />
              {block.caption && (
                <figcaption className="mt-2 text-body-sm text-on-surface-variant">
                  {block.caption}
                </figcaption>
              )}
            </figure>
          );
        }
        return (
          <p
            key={index}
            className="max-w-prose text-body-lg text-on-surface-variant"
          >
            {block.text}
          </p>
        );
      })}
    </article>
  );
}
