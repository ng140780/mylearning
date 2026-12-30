import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";

import { Accordion } from "../components/Accordion";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Input, Select, Textarea } from "../components/FormControls";
import { StaffOnly } from "../components/StaffOnly";
import { EmptyState, LoadingState } from "../components/States";
import {
  archiveCourse,
  createLesson,
  createSection,
  createTopic,
  deleteLesson,
  deleteSection,
  deleteTopic,
  duplicateCourse,
  getCourseForAuthoring,
  getCourseReferences,
  publishCourse,
  reorderLessons,
  reorderSections,
  reorderTopics,
  updateCourse,
  updateLesson,
  updateSection,
  updateTopic,
  validateCourse,
} from "../services/authoringService";
import type { CourseDetail, Lesson } from "../types/course";

export function AdminCourseEditorPage() {
  return <StaffOnly><AdminCourseEditorContent /></StaffOnly>;
}

function AdminCourseEditorContent() {
  const { courseSlug } = useParams();
  const [course, setCourse] = useState<CourseDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [issues, setIssues] = useState<string[]>([]);
  const [references, setReferences] = useState<Awaited<ReturnType<typeof getCourseReferences>> | null>(null);
  const [newSectionTitle, setNewSectionTitle] = useState("");

  async function reload() {
    if (!courseSlug) return;
    const data = await getCourseForAuthoring(courseSlug);
    setCourse(data);
  }

  useEffect(() => {
    if (!courseSlug) return;
    let active = true;
    setLoading(true);
    Promise.all([
      getCourseForAuthoring(courseSlug),
      getCourseReferences(courseSlug),
    ])
      .then(([courseData, referenceData]) => {
        if (!active) return;
        setCourse(courseData);
        setReferences(referenceData);
      })
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load course"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [courseSlug]);

  async function saveCourse(field: string, value: unknown) {
    if (!courseSlug) return;
    try {
      await updateCourse(courseSlug, { [field]: value } as never);
      setMessage("Course changes saved.");
      await reload();
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to save course"); }
  }

  async function publish() {
    if (!courseSlug) return;
    try {
      const result = await publishCourse(courseSlug);
      setCourse(result);
      setIssues([]);
      setMessage("Course published.");
    } catch (cause) {
      if (typeof cause === "object" && cause && "message" in cause) setError(String((cause as { message: unknown }).message));
      await checkValidation();
    }
  }

  async function checkValidation() {
    if (!courseSlug) return;
    const data = await validateCourse(courseSlug);
    setIssues(data.issues);
  }

  async function archive() {
    if (!courseSlug) return;
    const data = await archiveCourse(courseSlug);
    setCourse(data);
    setMessage("Course archived.");
  }

  async function duplicate() {
    if (!courseSlug) return;
    const data = await duplicateCourse(courseSlug);
    setMessage(`Created duplicate: ${data.title}`);
  }

  if (loading) return <LoadingState label="Loading course editor" />;
  if (!course) return <EmptyState title="Course not found" description="The course could not be loaded." />;

  return (
    <div className="flex flex-col gap-6">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div><p className="text-label-md uppercase tracking-wide text-primary">Administration</p><h1 className="font-headline text-headline-lg font-bold">{course.title}</h1></div>
        <div className="flex flex-wrap gap-2"><Badge tone={course.publication_status === "published" ? "success" : "neutral"}>{course.publication_status}</Badge><Button onClick={publish}>Validate & publish</Button><Button variant="secondary" onClick={archive}>Archive</Button><Button variant="secondary" onClick={duplicate}>Duplicate</Button></div>
      </header>
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {message && <Card className="p-3" role="status">{message}</Card>}
      {issues.length > 0 && <Card className="border-warning bg-warning-container p-4"><h2 className="font-headline text-headline-sm">Publishing issues</h2><ul className="mt-2 list-disc pl-5">{issues.map((issue) => <li key={issue}>{issue}</li>)}</ul></Card>}

      <Card className="grid gap-4 p-5 md:grid-cols-2">
        <label className="flex flex-col gap-1 text-label-md">Title<Input value={course.title} onChange={(event) => setCourse({ ...course, title: event.target.value })} onBlur={() => saveCourse("title", course.title)} /></label>
        <label className="flex flex-col gap-1 text-label-md">Slug<Input value={course.slug} onChange={(event) => setCourse({ ...course, slug: event.target.value })} onBlur={() => saveCourse("slug", course.slug)} /></label>
        <label className="flex flex-col gap-1 text-label-md md:col-span-2">Short description<Textarea value={course.short_description} onChange={(event) => setCourse({ ...course, short_description: event.target.value })} onBlur={() => saveCourse("short_description", course.short_description)} /></label>
        <label className="flex flex-col gap-1 text-label-md md:col-span-2">Description<Textarea value={course.description} onChange={(event) => setCourse({ ...course, description: event.target.value })} onBlur={() => saveCourse("description", course.description)} /></label>
        <label className="flex flex-col gap-1 text-label-md">Difficulty<Select value={course.difficulty} onChange={(event) => { const value = event.target.value as CourseDetail["difficulty"]; setCourse({ ...course, difficulty: value }); void saveCourse("difficulty", value); }}><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></Select></label>
        <label className="flex flex-col gap-1 text-label-md">Estimated minutes<Input type="number" value={course.estimated_duration} onChange={(event) => { const value = Number(event.target.value); setCourse({ ...course, estimated_duration: value }); }} onBlur={() => saveCourse("estimated_duration", course.estimated_duration)} /></label>
        <label className="flex flex-col gap-1 text-label-md md:col-span-2">Learning objectives (one per line)<Textarea value={course.learning_objectives.join("\n")} onChange={(event) => setCourse({ ...course, learning_objectives: event.target.value.split("\n").filter((item) => item.trim()) })} onBlur={() => saveCourse("learning_objectives", course.learning_objectives)} /></label>
      </Card>

      {references && (
        <Card className="p-5">
          <h2 className="font-headline text-headline-sm">Reuse references</h2>
          <p className="mt-2 text-body-sm text-on-surface-variant">
            Pathways: {references.pathways.length} · Programme nodes: {references.programme_nodes.length} · Activities: {references.activities.length}
          </p>
        </Card>
      )}

      <Card className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3"><h2 className="font-headline text-headline-md">Visual curriculum builder</h2><Badge tone="neutral">{course.sections.length} sections</Badge></div>
        <div className="mt-4 flex gap-2"><Input aria-label="New section title" placeholder="New section title" value={newSectionTitle} onChange={(event) => setNewSectionTitle(event.target.value)} /><Button onClick={async () => { if (!newSectionTitle.trim()) return; await createSection({ course: course.id, title: newSectionTitle, description: "", display_order: course.sections.length }); setNewSectionTitle(""); await reload(); }}>Add section</Button></div>
        {course.sections.length === 0 ? <div className="mt-4"><EmptyState title="No sections" description="Add a section to begin the curriculum." /></div> : (
          <div className="mt-4 flex flex-col gap-3">
            {course.sections.map((section, sectionIndex) => (
              <Card key={section.id} className="p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <Input aria-label={`Section ${section.title}`} value={section.title} onChange={(event) => setCourse({ ...course, sections: course.sections.map((item) => item.id === section.id ? { ...item, title: event.target.value } : item) })} onBlur={() => updateSection(section.id, { title: section.title })} />
                  <div className="flex gap-2"><Button variant="secondary" disabled={sectionIndex === 0} onClick={async () => { const ids=[...course.sections]; [ids[sectionIndex-1],ids[sectionIndex]]=[ids[sectionIndex],ids[sectionIndex-1]]; await reorderSections(course.id, ids.map((item)=>item.id)); await reload(); }}>Up</Button><Button variant="secondary" disabled={sectionIndex === course.sections.length-1} onClick={async () => { const ids=[...course.sections]; [ids[sectionIndex],ids[sectionIndex+1]]=[ids[sectionIndex+1],ids[sectionIndex]]; await reorderSections(course.id, ids.map((item)=>item.id)); await reload(); }}>Down</Button><Button variant="secondary" onClick={async () => { await deleteSection(section.id); await reload(); }}>Delete</Button></div>
                </div>
                <Textarea aria-label={`Description for ${section.title}`} className="mt-3" value={section.description} onChange={(event) => setCourse({ ...course, sections: course.sections.map((item) => item.id === section.id ? { ...item, description: event.target.value } : item) })} onBlur={() => updateSection(section.id, { description: section.description })} />
                <div className="mt-3">
                  {section.topics.map((topic, topicIndex) => (
                    <Card key={topic.id} className="mb-3 p-3">
                      <div className="flex flex-wrap items-center justify-between gap-2"><Input aria-label={`Topic ${topic.title}`} value={topic.title} onChange={(event) => setCourse({ ...course, sections: course.sections.map((item) => item.id === section.id ? { ...item, topics: item.topics.map((entry) => entry.id === topic.id ? { ...entry, title: event.target.value } : entry) } : item) })} onBlur={() => updateTopic(topic.id, { title: topic.title })} /><div className="flex gap-2"><Button variant="secondary" onClick={async () => { await createLesson({ topic: topic.id, title: "New lesson", slug: "new-lesson", description: "", lesson_type: "text", content: [{ type:"paragraph", text:"" }], video_url:"", duration:10, display_order:topic.lessons.length, publication_status:"draft" }); await reload(); }}>Add lesson</Button><Button variant="secondary" disabled={topicIndex === 0} onClick={async () => { const ids=[...section.topics]; [ids[topicIndex-1],ids[topicIndex]]=[ids[topicIndex],ids[topicIndex-1]]; await reorderTopics(section.id, ids.map((item)=>item.id)); await reload(); }}>Up</Button><Button variant="secondary" disabled={topicIndex === section.topics.length-1} onClick={async () => { const ids=[...section.topics]; [ids[topicIndex],ids[topicIndex+1]]=[ids[topicIndex+1],ids[topicIndex]]; await reorderTopics(section.id, ids.map((item)=>item.id)); await reload(); }}>Down</Button><Button variant="secondary" onClick={async () => { await deleteTopic(topic.id); await reload(); }}>Delete</Button></div></div>
                      <LessonList topic={topic} reload={reload} reorderLessons={reorderLessons} updateLesson={updateLesson} deleteLesson={deleteLesson} />
                    </Card>
                  ))}
                  <Button variant="secondary" onClick={async () => { await createTopic({ section: section.id, title: "New topic", description: "", display_order: section.topics.length }); await reload(); }}>Add topic</Button>
                </div>
              </Card>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}

function LessonList({
  topic,
  reload,
  reorderLessons,
  updateLesson,
  deleteLesson,
}: {
  topic: CourseDetail["sections"][number]["topics"][number];
  reload: () => Promise<void>;
  reorderLessons: (topicId: number, orderedIds: number[]) => Promise<Lesson[]>;
  updateLesson: (
    id: number,
    values: Partial<{
      topic: number;
      title: string;
      slug: string;
      description: string;
      lesson_type: "text" | "video" | "mixed";
      content: Array<Record<string, unknown>>;
      video_url: string;
      duration: number;
      display_order: number;
      publication_status: "draft" | "published" | "archived";
    }>,
  ) => Promise<Lesson>;
  deleteLesson: (id: number) => Promise<void>;
}) {
  return (
    <div className="mt-3 flex flex-col gap-2">
      {topic.lessons.map((lesson, lessonIndex) => (
        <Accordion key={lesson.id} items={[{
          title: lesson.title,
          content: <LessonEditor lesson={lesson} topic={topic} reload={reload} updateLesson={updateLesson} deleteLesson={deleteLesson} lessonIndex={lessonIndex} reorderLessons={reorderLessons} />,
        }]} />
      ))}
    </div>
  );
}

function LessonEditor({
  lesson,
  topic,
  reload,
  updateLesson,
  deleteLesson,
  lessonIndex,
  reorderLessons,
}: {
  lesson: Lesson;
  topic: CourseDetail["sections"][number]["topics"][number];
  reload: () => Promise<void>;
  updateLesson: (
    id: number,
    values: Partial<{
      topic: number;
      title: string;
      slug: string;
      description: string;
      lesson_type: "text" | "video" | "mixed";
      content: Array<Record<string, unknown>>;
      video_url: string;
      duration: number;
      display_order: number;
      publication_status: "draft" | "published" | "archived";
    }>,
  ) => Promise<Lesson>;
  deleteLesson: (id: number) => Promise<void>;
  lessonIndex: number;
  reorderLessons: (topicId: number, orderedIds: number[]) => Promise<Lesson[]>;
}) {
  const [draft, setDraft] = useState(lesson);
  const [message, setMessage] = useState("");
  return (
    <div className="grid gap-3 md:grid-cols-2">
      <Input aria-label={`Lesson title ${lesson.title}`} value={draft.title} onChange={(event) => setDraft({ ...draft, title: event.target.value })} />
      <Select aria-label={`Lesson type ${lesson.title}`} value={draft.lesson_type} onChange={(event) => setDraft({ ...draft, lesson_type: event.target.value as Lesson["lesson_type"] })}><option value="text">Text</option><option value="video">Video</option><option value="mixed">Mixed</option></Select>
      <Textarea aria-label={`Lesson description ${lesson.title}`} className="md:col-span-2" value={draft.description} onChange={(event) => setDraft({ ...draft, description: event.target.value })} />
      <Input aria-label={`Video URL ${lesson.title}`} placeholder="Video URL" value={draft.video_url} onChange={(event) => setDraft({ ...draft, video_url: event.target.value })} />
      <Input aria-label={`Lesson duration ${lesson.title}`} type="number" value={draft.duration} onChange={(event) => setDraft({ ...draft, duration: Number(event.target.value) })} />
      <Textarea aria-label={`Structured lesson content ${lesson.title}`} className="md:col-span-2 font-mono" value={JSON.stringify(draft.content, null, 2)} onChange={(event) => { try { setDraft({ ...draft, content: JSON.parse(event.target.value) as Lesson["content"] }); } catch { setMessage("Content JSON is invalid."); } }} />
      <div className="flex flex-wrap gap-2 md:col-span-2">
        <Button onClick={async () => { await updateLesson(draft.id, { title:draft.title, description:draft.description, lesson_type:draft.lesson_type, content:draft.content as unknown as Array<Record<string, unknown>>, video_url:draft.video_url, duration:draft.duration, publication_status:draft.publication_status }); setMessage("Lesson saved."); await reload(); }}>Save lesson</Button>
        <Select aria-label={`Lesson status ${lesson.title}`} value={draft.publication_status} onChange={(event) => { const status = event.target.value as Lesson["publication_status"]; setDraft({ ...draft, publication_status: status }); void updateLesson(draft.id, { publication_status: status }); }}><option value="draft">Draft</option><option value="published">Published</option><option value="archived">Archived</option></Select>
        <Button variant="secondary" disabled={lessonIndex === 0} onClick={async () => { const ids=[...topic.lessons]; [ids[lessonIndex-1],ids[lessonIndex]]=[ids[lessonIndex],ids[lessonIndex-1]]; await reorderLessons(topic.id, ids.map((item)=>item.id)); await reload(); }}>Up</Button>
        <Button variant="secondary" disabled={lessonIndex === topic.lessons.length-1} onClick={async () => { const ids=[...topic.lessons]; [ids[lessonIndex],ids[lessonIndex+1]]=[ids[lessonIndex+1],ids[lessonIndex]]; await reorderLessons(topic.id, ids.map((item)=>item.id)); await reload(); }}>Down</Button>
        <Button variant="secondary" onClick={async () => { await deleteLesson(draft.id); await reload(); }}>Delete</Button>
      </div>
      {message && <p className="text-body-sm text-tertiary md:col-span-2" role="status">{message}</p>}
    </div>
  );
}
