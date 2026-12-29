import { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { StaffOnly } from "../components/StaffOnly";
import { Input, Select, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { getCourses } from "../services/courseService";
import {
  addCourseToProgrammeNode,
  createProgrammeNode,
  deleteProgrammeNode,
  getProgramme,
  removeCourseFromProgrammeNode,
  reorderProgrammeCourses,
  reorderProgrammeNodes,
  updateProgrammeNode,
} from "../services/programmeService";
import type { CourseListItem } from "../types/course";
import type { AcademicProgramme, ProgrammeNode } from "../types/programme";

function flattenNodes(
  nodes: ProgrammeNode[],
  depth = 0,
): Array<{ node: ProgrammeNode; depth: number }> {
  return nodes.flatMap((node) => [
    { node, depth },
    ...flattenNodes(node.children, depth + 1),
  ]);
}

interface NodeEditorProps {
  node: ProgrammeNode;
  siblings: ProgrammeNode[];
  courses: CourseListItem[];
  nodeOptions: Array<{ id: number; label: string }>;
  programmeSlug: string;
  onRefresh: () => Promise<void>;
  onError: (message: string) => void;
}

function NodeEditor({
  node,
  siblings,
  courses,
  nodeOptions,
  programmeSlug,
  onRefresh,
  onError,
}: NodeEditorProps) {
  const [title, setTitle] = useState(node.title);
  const [nodeType, setNodeType] = useState(node.node_type);
  const [description, setDescription] = useState(node.description);
  const [parent, setParent] = useState(
    node.parent === null ? "" : String(node.parent),
  );
  const [courseId, setCourseId] = useState("");

  async function runChange(change: () => Promise<unknown>) {
    onError("");
    try {
      await change();
      await onRefresh();
    } catch (cause) {
      onError(
        cause instanceof Error ? cause.message : "The structure change failed",
      );
    }
  }

  const index = siblings.findIndex((sibling) => sibling.id === node.id);
  const reordered = (direction: -1 | 1) => {
    const target = index + direction;
    if (target < 0 || target >= siblings.length) return;
    const ids = siblings.map((item) => item.id);
    [ids[index], ids[target]] = [ids[target], ids[index]];
    void runChange(() =>
      reorderProgrammeNodes(programmeSlug, node.parent, ids),
    );
  };

  return (
    <li className="rounded border border-outline-variant bg-surface p-4">
      <form
        className="grid gap-2 md:grid-cols-[1fr_12rem]"
        onSubmit={(event) => {
          event.preventDefault();
          void runChange(() =>
            updateProgrammeNode(node.id, {
              title,
              node_type: nodeType,
              description,
            }),
          );
        }}
      >
        <Input
          aria-label={`${node.title} label`}
          value={title}
          onChange={(event) => setTitle(event.target.value)}
        />
        <Input
          aria-label={`${node.title} node type`}
          value={nodeType}
          onChange={(event) => setNodeType(event.target.value)}
        />
        <Textarea
          aria-label={`${node.title} description`}
          value={description}
          onChange={(event) => setDescription(event.target.value)}
          className="md:col-span-2"
        />
        <Button
          type="submit"
          variant="secondary"
          className="md:col-span-2 md:justify-self-start"
        >
          Save node
        </Button>
      </form>

      <div className="mt-3 flex flex-wrap items-center gap-2">
        <Button
          variant="secondary"
          aria-label={`Move ${node.title} earlier`}
          disabled={index <= 0}
          onClick={() => reordered(-1)}
        >
          ↑
        </Button>
        <Button
          variant="secondary"
          aria-label={`Move ${node.title} later`}
          disabled={index < 0 || index >= siblings.length - 1}
          onClick={() => reordered(1)}
        >
          ↓
        </Button>
        <Select
          aria-label={`Move ${node.title} under another node`}
          value={parent}
          onChange={(event) => setParent(event.target.value)}
        >
          <option value="">Top level</option>
          {nodeOptions.map(
            (option) =>
              option.id !== node.id && (
                <option key={option.id} value={option.id}>
                  {option.label}
                </option>
              ),
          )}
        </Select>
        <Button
          variant="secondary"
          onClick={() =>
            void runChange(() =>
              updateProgrammeNode(node.id, {
                parent_id: parent ? Number(parent) : null,
              }),
            )
          }
        >
          Move node
        </Button>
        <Button
          variant="danger"
          onClick={() => {
            if (
              window.confirm(`Remove "${node.title}" and its nested structure?`)
            ) {
              void runChange(() => deleteProgrammeNode(node.id));
            }
          }}
        >
          Remove
        </Button>
      </div>

      <div className="mt-4 rounded bg-surface-container-low p-3">
        <h4 className="text-label-md font-semibold">Assigned courses</h4>
        {node.courses.length ? (
          <ul className="mt-2 flex flex-col gap-2">
            {node.courses.map((link, index) => (
              <li
                key={link.id}
                className="flex items-center justify-between gap-2 text-body-sm"
              >
                <span>{link.course.title}</span>
                <div className="flex gap-1">
                  <Button
                    variant="text"
                    aria-label={`Move ${link.course.title} earlier`}
                    disabled={index === 0}
                    onClick={() =>
                      void runChange(() =>
                        reorderProgrammeCourses(
                          node.id,
                          node.courses.map((item, position) =>
                            position === index
                              ? node.courses[index - 1].id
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
                    variant="text"
                    aria-label={`Move ${link.course.title} later`}
                    disabled={index === node.courses.length - 1}
                    onClick={() =>
                      void runChange(() =>
                        reorderProgrammeCourses(
                          node.id,
                          node.courses.map((item, position) =>
                            position === index
                              ? node.courses[index + 1].id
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
                    variant="text"
                    onClick={() =>
                      void runChange(() =>
                        removeCourseFromProgrammeNode(node.id, link.id),
                      )
                    }
                  >
                    Remove
                  </Button>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-1 text-body-sm text-on-surface-variant">
            No courses assigned.
          </p>
        )}
        <div className="mt-3 flex flex-wrap gap-2">
          <Select
            aria-label={`Select course for ${node.title}`}
            value={courseId}
            onChange={(event) => setCourseId(event.target.value)}
            className="min-w-52"
          >
            <option value="">Choose an existing course</option>
            {courses
              .filter(
                (course) =>
                  !node.courses.some((link) => link.course.id === course.id),
              )
              .map((course) => (
                <option key={course.id} value={course.id}>
                  {course.title}
                </option>
              ))}
          </Select>
          <Button
            disabled={!courseId}
            onClick={() =>
              void runChange(async () => {
                await addCourseToProgrammeNode(node.id, Number(courseId));
                setCourseId("");
              })
            }
          >
            Assign course
          </Button>
        </div>
      </div>

      {node.children.length > 0 && (
        <ul className="mt-4 ml-3 flex flex-col gap-3 border-l border-outline-variant pl-4">
          {node.children.map((child) => (
            <NodeEditor
              key={child.id}
              node={child}
              siblings={node.children}
              courses={courses}
              nodeOptions={nodeOptions}
              programmeSlug={programmeSlug}
              onRefresh={onRefresh}
              onError={onError}
            />
          ))}
        </ul>
      )}
    </li>
  );
}

export function ProgrammeEditorPage() {
  const { programmeId = "" } = useParams();
  const [programme, setProgramme] = useState<AcademicProgramme | null>(null);
  const [courses, setCourses] = useState<CourseListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [newTitle, setNewTitle] = useState("");
  const [newType, setNewType] = useState("");
  const [newDescription, setNewDescription] = useState("");
  const [newParent, setNewParent] = useState("");

  const refresh = useCallback(async () => {
    const updated = await getProgramme(programmeId);
    setProgramme(updated);
  }, [programmeId]);

  useEffect(() => {
    let active = true;
    Promise.all([getProgramme(programmeId), getCourses()])
      .then(([programmeData, courseData]) => {
        if (!active) return;
        setProgramme(programmeData);
        setCourses(courseData.results);
      })
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error ? cause.message : "Unable to load editor",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [programmeId]);

  const flattened = useMemo(
    () => flattenNodes(programme?.structure ?? []),
    [programme],
  );
  const nodeOptions = flattened.map(({ node, depth }) => ({
    id: node.id,
    label: `${"— ".repeat(depth)}${node.node_type}: ${node.title}`,
  }));

  async function createNode(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!programme) return;
    setError("");
    try {
      await createProgrammeNode({
        programme_id: programme.id,
        parent_id: newParent ? Number(newParent) : null,
        title: newTitle,
        node_type: newType,
        description: newDescription,
      });
      setNewTitle("");
      setNewType("");
      setNewDescription("");
      await refresh();
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Unable to create structure node",
      );
    }
  }

  if (loading) return <LoadingState label="Loading programme editor" />;
  if (!programme)
    return (
      <EmptyState
        title="Programme unavailable"
        description={error || "This programme could not be loaded."}
      />
    );

  return (
    <StaffOnly>
      <div className="flex flex-col gap-6">
        <Link
          to={`/programmes/${programme.slug}`}
          className="text-label-md text-primary"
        >
          ← {programme.title}
        </Link>
        <header>
          <p className="text-label-md uppercase tracking-wide text-primary">
            Programme structure
          </p>
          <h1 className="font-headline text-headline-lg font-bold">
            Structure editor
          </h1>
          <p className="text-body-md text-on-surface-variant">
            Create configurable levels, nest or reorder nodes, and attach
            existing courses.
          </p>
        </header>
        {error && (
          <Card
            role="alert"
            className="border-error bg-error-container p-4 text-on-error-container"
          >
            {error}
          </Card>
        )}
        <Card className="p-5">
          <h2 className="font-headline text-headline-sm">Add structure node</h2>
          <form
            className="mt-3 grid gap-3 md:grid-cols-2"
            onSubmit={createNode}
          >
            <Input
              required
              aria-label="Node title"
              placeholder="For example: Year 1"
              value={newTitle}
              onChange={(event) => setNewTitle(event.target.value)}
            />
            <Input
              required
              aria-label="Node type"
              placeholder="Configurable type, for example: Year"
              value={newType}
              onChange={(event) => setNewType(event.target.value)}
            />
            <Select
              aria-label="Parent node"
              value={newParent}
              onChange={(event) => setNewParent(event.target.value)}
              className="md:col-span-2"
            >
              <option value="">Top-level node</option>
              {nodeOptions.map((option) => (
                <option key={option.id} value={option.id}>
                  {option.label}
                </option>
              ))}
            </Select>
            <Textarea
              aria-label="Node description"
              placeholder="Optional description"
              value={newDescription}
              onChange={(event) => setNewDescription(event.target.value)}
              className="md:col-span-2"
            />
            <Button type="submit">Add node</Button>
          </form>
        </Card>
        <Card className="p-5">
          <h2 className="mb-4 font-headline text-headline-md">
            {programme.title}
          </h2>
          {programme.structure?.length ? (
            <ul className="flex flex-col gap-3">
              {programme.structure.map((node) => (
                <NodeEditor
                  key={node.id}
                  node={node}
                  siblings={programme.structure ?? []}
                  courses={courses}
                  nodeOptions={nodeOptions}
                  programmeSlug={programme.slug}
                  onRefresh={refresh}
                  onError={setError}
                />
              ))}
            </ul>
          ) : (
            <EmptyState
              title="Structure not started"
              description="Add a configurable structure node above."
            />
          )}
        </Card>
      </div>
    </StaffOnly>
  );
}
