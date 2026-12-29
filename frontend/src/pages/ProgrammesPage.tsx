import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { StaffOnly } from "../components/StaffOnly";
import { Input, Select, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { saveProgramme, getProgrammes } from "../services/programmeService";
import type { AcademicProgramme } from "../types/programme";

export function ProgrammesPage() {
  const [programmes, setProgrammes] = useState<AcademicProgramme[]>([]);
  const [search, setSearch] = useState("");
  const [qualification, setQualification] = useState("");
  const [newQualification, setNewQualification] = useState("");
  const [page, setPage] = useState(1);
  const [count, setCount] = useState(0);
  const [nextPage, setNextPage] = useState<string | null>(null);
  const [previousPage, setPreviousPage] = useState<string | null>(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    getProgrammes({ search, qualification_type: qualification, page })
      .then((response) => {
        if (!active) return;
        setProgrammes(response.results);
        setCount(response.count);
        setNextPage(response.next);
        setPreviousPage(response.previous);
      })
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error
              ? cause.message
              : "Unable to load programmes",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [search, qualification, page]);

  function changeSearch(value: string) {
    setError("");
    setLoading(true);
    setPage(1);
    setSearch(value);
  }

  function changeQualification(value: string) {
    setError("");
    setLoading(true);
    setPage(1);
    setQualification(value);
  }

  async function createProgramme(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    try {
      const created = await saveProgramme({
        title,
        description,
        qualification_type: newQualification || "Custom qualification",
        learning_objectives: [],
        duration: 0,
        publication_status: "draft",
      });
      window.location.assign(`/programmes/${created.slug}`);
    } catch (cause) {
      setError(
        cause instanceof Error ? cause.message : "Unable to create programme",
      );
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">
          Qualifications
        </p>
        <h1 className="font-headline text-headline-lg font-bold">
          Academic programmes
        </h1>
        <p className="mt-1 text-body-md text-on-surface-variant">
          Build qualification structures from configurable levels and reusable
          courses.
        </p>
      </header>
      <Card className="grid gap-3 p-4 md:grid-cols-[1fr_14rem]">
        <Input
          aria-label="Search programmes"
          placeholder="Search programmes"
          value={search}
          onChange={(event) => changeSearch(event.target.value)}
        />
        <Select
          aria-label="Filter qualification type"
          value={qualification}
          onChange={(event) => changeQualification(event.target.value)}
        >
          <option value="">All qualifications</option>
          <option>Bachelor</option>
          <option>Master</option>
          <option>Diploma</option>
          <option>Custom qualification</option>
        </Select>
      </Card>
      <StaffOnly>
        <Card className="p-5">
          <h2 className="font-headline text-headline-sm">Create a programme</h2>
          <form
            className="mt-3 grid gap-3 md:grid-cols-2"
            onSubmit={createProgramme}
          >
            <Input
              required
              aria-label="New programme title"
              placeholder="Programme title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
            />
            <Select
              aria-label="New programme qualification"
              value={newQualification}
              onChange={(event) => setNewQualification(event.target.value)}
            >
              <option value="">Choose qualification type</option>
              <option>Bachelor</option>
              <option>Master</option>
              <option>Diploma</option>
              <option>Custom qualification</option>
            </Select>
            <Textarea
              required
              aria-label="New programme description"
              placeholder="Programme description"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              className="md:col-span-2"
            />
            <Button type="submit">Create programme</Button>
          </form>
        </Card>
      </StaffOnly>
      {error && (
        <p className="text-error" role="alert">
          {error}
        </p>
      )}
      {loading && <LoadingState label="Loading programmes" />}
      {!loading && programmes.length === 0 && (
        <EmptyState
          title="No programmes found"
          description="Create a programme or change your filters."
        />
      )}
      {!loading && programmes.length > 0 && (
        <>
          <p className="text-label-md text-on-surface-variant">
            Showing {programmes.length} of {count} programmes
          </p>
          <section className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
            {programmes.map((programme) => (
              <Card
                key={programme.id}
                interactive
                className="flex flex-col gap-3 p-5"
              >
                <div className="flex items-start justify-between gap-3">
                  <h2 className="font-headline text-headline-sm font-semibold">
                    {programme.title}
                  </h2>
                  <Badge tone="primary">{programme.qualification_type}</Badge>
                </div>
                <p className="flex-1 text-body-md text-on-surface-variant">
                  {programme.description}
                </p>
                <div className="flex items-center justify-between border-t border-outline-variant pt-3">
                  <span className="text-label-md text-on-surface-variant">
                    {programme.node_count} structure nodes ·{" "}
                    {programme.course_count} courses
                  </span>
                  <Link
                    to={`/programmes/${programme.slug}`}
                    className="rounded px-3 py-2 text-label-md text-primary hover:bg-primary-tint"
                  >
                    View
                  </Link>
                </div>
              </Card>
            ))}
          </section>
          <div className="flex justify-center gap-2">
            <Button
              variant="secondary"
              disabled={!previousPage}
              onClick={() => setPage((current) => Math.max(1, current - 1))}
            >
              Previous
            </Button>
            <span className="self-center text-label-md">Page {page}</span>
            <Button
              variant="secondary"
              disabled={!nextPage}
              onClick={() => setPage((current) => current + 1)}
            >
              Next
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
