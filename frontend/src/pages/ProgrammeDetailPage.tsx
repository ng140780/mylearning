import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { ActivityLinks } from "../components/ActivityLinks";
import { StaffOnly } from "../components/StaffOnly";
import { TargetProgressCard } from "../components/TargetProgressCard";
import { Input, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import {
  deleteProgramme,
  getProgramme,
  saveProgramme,
} from "../services/programmeService";
import type { AcademicProgramme, ProgrammeNode } from "../types/programme";
import { useCurrentSession } from "../hooks/useCurrentSession";

function ProgrammeTree({
  nodes,
  depth = 0,
}: {
  nodes: ProgrammeNode[];
  depth?: number;
}) {
  if (!nodes.length)
    return (
      <p className="text-body-sm text-on-surface-variant">
        No structure nodes yet.
      </p>
    );
  return (
    <ul
      className={`flex flex-col gap-3 ${depth ? "ml-5 border-l border-outline-variant pl-4" : ""}`}
    >
      {nodes.map((node) => (
        <li key={node.id} className="rounded border border-outline-variant p-4">
          <p className="text-label-md uppercase tracking-wide text-primary">
            {node.node_type}
          </p>
          <h3 className="font-headline text-headline-sm font-semibold">
            {node.title}
          </h3>
          {node.description && (
            <p className="mt-1 text-body-sm text-on-surface-variant">
              {node.description}
            </p>
          )}
          {node.courses.length > 0 && (
            <ul className="mt-2 list-disc pl-5 text-body-sm">
              {node.courses.map((link) => (
                <li key={link.id}>
                  <Link
                    to={`/courses/${link.course.slug}`}
                    className="text-primary"
                  >
                    {link.course.title}
                  </Link>
                </li>
              ))}
            </ul>
          )}
          <ActivityLinks activities={node.activities} />
          {node.children.length > 0 && (
            <div className="mt-3">
              <ProgrammeTree nodes={node.children} depth={depth + 1} />
            </div>
          )}
        </li>
      ))}
    </ul>
  );
}

export function ProgrammeDetailPage() {
  const { programmeId = "" } = useParams();
  const navigate = useNavigate();
  const { session } = useCurrentSession();
  const isStaff = session?.authenticated === true && session.is_staff;
  const [programme, setProgramme] = useState<AcademicProgramme | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [qualificationType, setQualificationType] = useState("");
  const [duration, setDuration] = useState("0");
  const [objectivesText, setObjectivesText] = useState("");

  useEffect(() => {
    let active = true;
    getProgramme(programmeId)
      .then((data) => {
        if (!active) return;
        setProgramme(data);
        setTitle(data.title);
        setDescription(data.description);
        setQualificationType(data.qualification_type);
        setDuration(String(data.duration));
        setObjectivesText(data.learning_objectives.join("\n"));
      })
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error ? cause.message : "Unable to load programme",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [programmeId]);

  if (loading) return <LoadingState label="Loading programme" />;
  if (error && !programme)
    return (
      <p role="alert" className="text-error">
        {error}
      </p>
    );
  if (!programme)
    return (
      <EmptyState
        title="Programme not found"
        description="This programme is unavailable."
      />
    );
  const currentProgramme = programme;

  async function update(payload: Partial<AcademicProgramme>) {
    setError("");
    try {
      await saveProgramme(payload, currentProgramme.slug);
      const updated = await getProgramme(currentProgramme.slug);
      setProgramme(updated);
      setTitle(updated.title);
      setDescription(updated.description);
      setQualificationType(updated.qualification_type);
      setDuration(String(updated.duration));
      setObjectivesText(updated.learning_objectives.join("\n"));
      setEditing(false);
    } catch (cause) {
      setError(
        cause instanceof Error ? cause.message : "Unable to save programme",
      );
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <Link to="/programmes" className="text-label-md text-primary">
        ← All programmes
      </Link>
      <Card className="p-6">
        {editing && isStaff ? (
          <form
            className="grid gap-3"
            onSubmit={(event) => {
              event.preventDefault();
              void update({
                title,
                description,
                qualification_type: qualificationType,
                duration: Number(duration),
                learning_objectives: objectivesText
                  .split("\n")
                  .map((item) => item.trim())
                  .filter(Boolean),
              });
            }}
          >
            <Input
              aria-label="Programme title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
            />
            <Textarea
              aria-label="Programme description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
            <Input
              aria-label="Qualification type"
              value={qualificationType}
              onChange={(event) => setQualificationType(event.target.value)}
            />
            <Input
              aria-label="Duration in months"
              type="number"
              min="0"
              value={duration}
              onChange={(event) => setDuration(event.target.value)}
            />
            <Textarea
              aria-label="Programme learning objectives"
              placeholder="One objective per line"
              value={objectivesText}
              onChange={(event) => setObjectivesText(event.target.value)}
            />
            <div className="flex gap-2">
              <Button type="submit">Save changes</Button>
              <Button variant="secondary" onClick={() => setEditing(false)}>
                Cancel
              </Button>
            </div>
          </form>
        ) : (
          <>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <Badge tone="primary">{programme.qualification_type}</Badge>
                <h1 className="mt-2 font-headline text-headline-lg font-bold">
                  {programme.title}
                </h1>
                <p className="mt-2 max-w-3xl text-body-md text-on-surface-variant">
                  {programme.description}
                </p>
              </div>
              <StaffOnly>
                <div className="flex flex-wrap gap-2">
                  <Button variant="secondary" onClick={() => setEditing(true)}>
                    Edit
                  </Button>
                  <Button
                    variant="secondary"
                    onClick={() =>
                      void update({
                        publication_status:
                          programme.publication_status === "published"
                            ? "draft"
                            : "published",
                      })
                    }
                  >
                    {programme.publication_status === "published"
                      ? "Unpublish"
                      : "Publish"}
                  </Button>
                  <Button
                    variant="secondary"
                    onClick={() =>
                      void update({ publication_status: "archived" })
                    }
                  >
                    Archive
                  </Button>
                  <Button
                    variant="danger"
                    onClick={() => {
                      if (
                        window.confirm(
                          "Delete this programme and its structure?",
                        )
                      )
                        void deleteProgramme(programme.slug)
                          .then(() => navigate("/programmes"))
                          .catch((cause: unknown) =>
                            setError(
                              cause instanceof Error
                                ? cause.message
                                : "Unable to delete programme",
                            ),
                          );
                    }}
                  >
                    Delete
                  </Button>
                </div>
              </StaffOnly>
            </div>
            <p className="mt-4 text-label-md text-on-surface-variant">
              {programme.duration ? `${programme.duration} months · ` : ""}
              {programme.node_count} nodes · {programme.course_count} courses ·{" "}
              {programme.publication_status}
            </p>
          </>
        )}
      </Card>
      <TargetProgressCard
        targetType="academicprogramme"
        targetId={programme.id}
        title={programme.title}
      />
      {error && (
        <p role="alert" className="text-error">
          {error}
        </p>
      )}
      <Card className="p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-headline text-headline-md">
              Programme structure
            </h2>
            <p className="text-body-sm text-on-surface-variant">
              Hierarchy labels and depth are configurable for this
              qualification.
            </p>
          </div>
          {isStaff && (
            <Link
              to={`/programmes/${programme.slug}/editor`}
              className="rounded bg-primary-container px-4 py-2 text-label-lg text-on-primary-container"
            >
              Edit structure
            </Link>
          )}
        </div>
        <ProgrammeTree nodes={programme.structure ?? []} />
      </Card>
      <Card className="p-5">
        <h2 className="font-headline text-headline-md">Learning objectives</h2>
        {programme.learning_objectives.length ? (
          <ul className="mt-3 list-disc space-y-2 pl-5">
            {programme.learning_objectives.map((objective) => (
              <li key={objective}>{objective}</li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-body-sm text-on-surface-variant">
            Objectives have not been added yet.
          </p>
        )}
      </Card>
    </div>
  );
}
