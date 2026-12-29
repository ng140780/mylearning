import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { StaffOnly } from "../components/StaffOnly";
import { TargetProgressCard } from "../components/TargetProgressCard";
import { Input, Select, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { getCourses } from "../services/courseService";
import {
  addPathwayCourse,
  createPathwayStage,
  deletePathwayStage,
  deletePathway,
  getPathway,
  removePathwayCourse,
  reorderPathwayCourses,
  reorderPathwayStages,
  savePathway,
} from "../services/pathwayService";
import type { CourseListItem } from "../types/course";
import type { LearningPathway } from "../types/pathway";
import { useCurrentSession } from "../hooks/useCurrentSession";

export function PathwayDetailPage() {
  const { pathwayId = "" } = useParams();
  const navigate = useNavigate();
  const { session } = useCurrentSession();
  const isStaff = session?.authenticated === true && session.is_staff;
  const [pathway, setPathway] = useState<LearningPathway | null>(null);
  const [courses, setCourses] = useState<CourseListItem[]>([]);
  const [edit, setEdit] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [difficulty, setDifficulty] = useState("beginner");
  const [estimatedDuration, setEstimatedDuration] = useState("0");
  const [objectivesText, setObjectivesText] = useState("");
  const [selectedCourse, setSelectedCourse] = useState("");
  const [selectedStage, setSelectedStage] = useState("");
  const [stageTitle, setStageTitle] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function refresh() {
    const [pathwayData, courseData] = await Promise.all([
      getPathway(pathwayId),
      getCourses(),
    ]);
    setPathway(pathwayData);
    setTitle(pathwayData.title);
    setDescription(pathwayData.description);
    setDifficulty(pathwayData.difficulty);
    setEstimatedDuration(String(pathwayData.estimated_duration));
    setObjectivesText(pathwayData.learning_objectives.join("\n"));
    setCourses(courseData.results);
  }

  useEffect(() => {
    let active = true;
    Promise.all([getPathway(pathwayId), getCourses()])
      .then(([pathwayData, courseData]) => {
        if (!active) return;
        setPathway(pathwayData);
        setTitle(pathwayData.title);
        setDescription(pathwayData.description);
        setDifficulty(pathwayData.difficulty);
        setEstimatedDuration(String(pathwayData.estimated_duration));
        setObjectivesText(pathwayData.learning_objectives.join("\n"));
        setCourses(courseData.results);
      })
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error ? cause.message : "Unable to load pathway",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [pathwayId]);

  async function perform(action: () => Promise<unknown>) {
    setError("");
    try {
      await action();
      await refresh();
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "The change could not be saved",
      );
    }
  }

  if (loading) return <LoadingState label="Loading pathway" />;
  if (error && !pathway)
    return (
      <p role="alert" className="text-error">
        {error}
      </p>
    );
  if (!pathway)
    return (
      <EmptyState
        title="Pathway not found"
        description="This pathway is unavailable."
      />
    );

  const links = pathway.course_links ?? [];
  const linkedCourseIds = new Set(links.map((link) => link.course.id));
  const availableCourses = courses.filter(
    (course) => !linkedCourseIds.has(course.id),
  );

  return (
    <div className="flex flex-col gap-6">
      <Link to="/pathways" className="text-label-md text-primary">
        ← All pathways
      </Link>
      <Card className="p-6">
        {edit && isStaff ? (
          <form
            className="grid gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              void perform(async () => {
                await savePathway(
                  {
                    title,
                    description,
                    short_description: description.slice(0, 320),
                    difficulty: difficulty as LearningPathway["difficulty"],
                    estimated_duration: Number(estimatedDuration),
                    learning_objectives: objectivesText
                      .split("\n")
                      .map((item) => item.trim())
                      .filter(Boolean),
                  },
                  pathway.slug,
                );
                setEdit(false);
              });
            }}
          >
            <Input
              aria-label="Pathway title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
            />
            <Textarea
              aria-label="Pathway description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
            <Select
              aria-label="Pathway difficulty"
              value={difficulty}
              onChange={(event) => setDifficulty(event.target.value)}
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </Select>
            <Input
              aria-label="Estimated duration in minutes"
              type="number"
              min="0"
              value={estimatedDuration}
              onChange={(event) => setEstimatedDuration(event.target.value)}
            />
            <Textarea
              aria-label="Pathway learning objectives"
              placeholder="One objective per line"
              value={objectivesText}
              onChange={(event) => setObjectivesText(event.target.value)}
            />
            <div className="flex gap-2">
              <Button type="submit">Save changes</Button>
              <Button variant="secondary" onClick={() => setEdit(false)}>
                Cancel
              </Button>
            </div>
          </form>
        ) : (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <Badge tone="primary">{pathway.difficulty}</Badge>
                <h1 className="mt-2 font-headline text-headline-lg font-bold">
                  {pathway.title}
                </h1>
                <p className="mt-2 max-w-3xl text-body-md text-on-surface-variant">
                  {pathway.description}
                </p>
              </div>
              <StaffOnly>
                <div className="flex flex-wrap gap-2">
                  <Button variant="secondary" onClick={() => setEdit(true)}>
                    Edit
                  </Button>
                  <Button
                    variant="secondary"
                    onClick={() =>
                      void perform(() =>
                        savePathway(
                          {
                            publication_status:
                              pathway.publication_status === "published"
                                ? "draft"
                                : "published",
                          },
                          pathway.slug,
                        ),
                      )
                    }
                  >
                    {pathway.publication_status === "published"
                      ? "Unpublish"
                      : "Publish"}
                  </Button>
                  <Button
                    variant="secondary"
                    onClick={() =>
                      void perform(() =>
                        savePathway(
                          {
                            publication_status: "archived",
                          },
                          pathway.slug,
                        ),
                      )
                    }
                  >
                    Archive
                  </Button>
                  <Button
                    variant="danger"
                    onClick={() => {
                      if (
                        window.confirm(
                          "Delete this pathway? Its course links will be removed.",
                        )
                      ) {
                        void deletePathway(pathway.slug)
                          .then(() => navigate("/pathways"))
                          .catch((cause: unknown) =>
                            setError(
                              cause instanceof Error
                                ? cause.message
                                : "Unable to delete pathway",
                            ),
                          );
                      }
                    }}
                  >
                    Delete
                  </Button>
                </div>
              </StaffOnly>
            </div>
            <p className="mt-4 text-label-md text-on-surface-variant">
              {links.length} courses · {pathway.estimated_duration} minutes ·{" "}
              {pathway.publication_status}
            </p>
          </>
        )}
      </Card>
      {error && (
        <p role="alert" className="text-error">
          {error}
        </p>
      )}
      <Card className="p-5">
        <h2 className="font-headline text-headline-md">Learning objectives</h2>
        {pathway.learning_objectives.length ? (
          <ul className="mt-3 list-disc space-y-2 pl-5 text-body-md">
            {pathway.learning_objectives.map((objective) => (
              <li key={objective}>{objective}</li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-body-sm text-on-surface-variant">
            Objectives have not been added yet.
          </p>
        )}
      </Card>
      <TargetProgressCard
        targetType="learningpathway"
        targetId={pathway.id}
        title={pathway.title}
      />
      <Card className="p-5">
        <h2 className="font-headline text-headline-md">Pathway stages</h2>
        {(pathway.stages ?? []).length === 0 ? (
          <p className="mt-2 text-body-sm text-on-surface-variant">
            Stages are optional groupings. Add one to organize related courses.
          </p>
        ) : (
          <ol className="mt-3 flex flex-wrap gap-2">
            {(pathway.stages ?? []).map((stage, index, stages) => (
              <li
                key={stage.id}
                className="flex items-center gap-2 rounded-full border border-outline-variant px-3 py-1.5 text-label-md"
              >
                {stage.title}
                {isStaff && (
                  <Button
                    variant="text"
                    aria-label={`Remove stage ${stage.title}`}
                    onClick={() => {
                      if (
                        window.confirm(
                          `Remove stage "${stage.title}"? Courses remain in the pathway without a stage.`,
                        )
                      ) {
                        void perform(() => deletePathwayStage(stage.id));
                      }
                    }}
                  >
                    ×
                  </Button>
                )}
                {isStaff && (
                  <Button
                    variant="text"
                    aria-label={`Move stage ${stage.title} earlier`}
                    disabled={index === 0}
                    onClick={() =>
                      void perform(() =>
                        reorderPathwayStages(
                          pathway.slug,
                          stages.map((item, position) =>
                            position === index
                              ? stages[index - 1].id
                              : position === index - 1
                                ? stage.id
                                : item.id,
                          ),
                        ),
                      )
                    }
                  >
                    ↑
                  </Button>
                )}
                {isStaff && (
                  <Button
                    variant="text"
                    aria-label={`Move stage ${stage.title} later`}
                    disabled={index === stages.length - 1}
                    onClick={() =>
                      void perform(() =>
                        reorderPathwayStages(
                          pathway.slug,
                          stages.map((item, position) =>
                            position === index
                              ? stages[index + 1].id
                              : position === index + 1
                                ? stage.id
                                : item.id,
                          ),
                        ),
                      )
                    }
                  >
                    ↓
                  </Button>
                )}
              </li>
            ))}
          </ol>
        )}
      </Card>
      <Card className="p-5">
        <h2 className="font-headline text-headline-md">Course sequence</h2>
        {isStaff && (
          <div className="mt-4 flex flex-wrap gap-2">
            <Input
              aria-label="New pathway stage"
              placeholder="Optional stage name"
              value={stageTitle}
              onChange={(event) => setStageTitle(event.target.value)}
            />
            <Button
              variant="secondary"
              disabled={!stageTitle.trim()}
              onClick={() =>
                void perform(async () => {
                  await createPathwayStage(pathway.id, stageTitle, "");
                  setStageTitle("");
                })
              }
            >
              Add stage
            </Button>
          </div>
        )}
        {isStaff && (
          <div className="mt-3 flex flex-wrap gap-2">
            <select
              aria-label="Choose course to add"
              className="min-h-10 rounded border border-outline-variant bg-surface px-3"
              value={selectedCourse}
              onChange={(event) => setSelectedCourse(event.target.value)}
            >
              <option value="">Select an existing course</option>
              {availableCourses.map((course) => (
                <option key={course.id} value={course.id}>
                  {course.title}
                </option>
              ))}
            </select>
            <select
              aria-label="Choose a pathway stage"
              className="min-h-10 rounded border border-outline-variant bg-surface px-3"
              value={selectedStage}
              onChange={(event) => setSelectedStage(event.target.value)}
            >
              <option value="">No stage</option>
              {(pathway.stages ?? []).map((stage) => (
                <option key={stage.id} value={stage.id}>
                  {stage.title}
                </option>
              ))}
            </select>
            <Button
              disabled={!selectedCourse}
              onClick={() =>
                void perform(async () => {
                  await addPathwayCourse(
                    pathway.slug,
                    Number(selectedCourse),
                    selectedStage ? Number(selectedStage) : undefined,
                  );
                  setSelectedCourse("");
                  setSelectedStage("");
                })
              }
            >
              Add course
            </Button>
          </div>
        )}
        {links.length === 0 ? (
          <div className="mt-4">
            <EmptyState
              title="No courses yet"
              description="Add an existing course to begin this learning journey."
            />
          </div>
        ) : (
          <ol className="mt-4 flex flex-col gap-3">
            {links.map((link, index) => (
              <li
                key={link.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded border border-outline-variant p-4"
              >
                <div>
                  {link.stage && (
                    <p className="text-label-md text-primary">
                      {link.stage.title}
                    </p>
                  )}
                  {!link.stage && (
                    <p className="text-label-md text-on-surface-variant">
                      Course {index + 1}
                    </p>
                  )}
                  <Link
                    className="font-headline text-headline-sm font-semibold hover:text-primary"
                    to={`/courses/${link.course.slug}`}
                  >
                    {link.course.title}
                  </Link>
                  <p className="text-body-sm text-on-surface-variant">
                    {link.course.short_description}
                  </p>
                </div>
                {isStaff && (
                  <div className="flex gap-2">
                    <Button
                      variant="secondary"
                      disabled={index === 0}
                      aria-label={`Move ${link.course.title} earlier`}
                      onClick={() =>
                        void perform(() =>
                          reorderPathwayCourses(
                            pathway.slug,
                            links.map((item, position) =>
                              position === index
                                ? links[index - 1].id
                                : position === index - 1
                                  ? link.id
                                  : item.id,
                            ),
                          ),
                        )
                      }
                    >
                      ↑
                    </Button>
                    <Button
                      variant="secondary"
                      disabled={index === links.length - 1}
                      aria-label={`Move ${link.course.title} later`}
                      onClick={() =>
                        void perform(() =>
                          reorderPathwayCourses(
                            pathway.slug,
                            links.map((item, position) =>
                              position === index
                                ? links[index + 1].id
                                : position === index + 1
                                  ? link.id
                                  : item.id,
                            ),
                          ),
                        )
                      }
                    >
                      ↓
                    </Button>
                    <Button
                      variant="danger"
                      onClick={() =>
                        void perform(() =>
                          removePathwayCourse(pathway.slug, link.id),
                        )
                      }
                    >
                      Remove
                    </Button>
                  </div>
                )}
              </li>
            ))}
          </ol>
        )}
      </Card>
    </div>
  );
}
