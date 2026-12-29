import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { StaffOnly } from "../components/StaffOnly";
import { Input, Select, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { getPathways, savePathway } from "../services/pathwayService";
import type { PathwayPage } from "../types/pathway";

export function PathwaysPage() {
  const [pageData, setPageData] = useState<PathwayPage | null>(null);
  const [search, setSearch] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [page, setPage] = useState(1);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let active = true;
    getPathways({ search, difficulty, page })
      .then((response) => active && setPageData(response))
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error ? cause.message : "Unable to load pathways",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [search, difficulty, page]);

  function changeSearch(value: string) {
    setError("");
    setLoading(true);
    setPage(1);
    setSearch(value);
  }

  function changeDifficulty(value: string) {
    setError("");
    setLoading(true);
    setPage(1);
    setDifficulty(value);
  }

  const items = pageData?.results ?? [];

  async function createPathway(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const created = await savePathway({
        title,
        description,
        short_description: description.slice(0, 320),
        learning_objectives: [],
        difficulty: "beginner",
        estimated_duration: 0,
        publication_status: "draft",
      });
      window.location.assign(`/pathways/${created.slug}`);
    } catch (cause) {
      setError(
        cause instanceof Error ? cause.message : "Unable to create pathway",
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">
          Learning journeys
        </p>
        <h1 className="font-headline text-headline-lg font-bold">
          Learning pathways
        </h1>
        <p className="mt-1 text-body-md text-on-surface-variant">
          Arrange reusable courses into goal-focused learning sequences.
        </p>
      </header>
      <Card className="grid gap-3 p-4 md:grid-cols-[1fr_12rem]">
        <Input
          aria-label="Search pathways"
          placeholder="Search pathways"
          value={search}
          onChange={(event) => changeSearch(event.target.value)}
        />
        <Select
          aria-label="Filter pathway difficulty"
          value={difficulty}
          onChange={(event) => changeDifficulty(event.target.value)}
        >
          <option value="">All difficulty levels</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </Select>
      </Card>
      <StaffOnly>
        <Card className="p-5">
          <h2 className="font-headline text-headline-sm">Create a pathway</h2>
          <form
            className="mt-3 grid gap-3 md:grid-cols-2"
            onSubmit={createPathway}
          >
            <Input
              required
              aria-label="New pathway title"
              placeholder="Pathway title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
            />
            <Textarea
              required
              aria-label="New pathway description"
              placeholder="Describe the learning goal"
              value={description}
              onChange={(event) => setDescription(event.target.value)}
              className="md:row-span-2"
            />
            <Button type="submit" disabled={saving || !title.trim()}>
              {saving ? "Creating…" : "Create pathway"}
            </Button>
          </form>
        </Card>
      </StaffOnly>
      {error && (
        <p className="text-error" role="alert">
          {error}
        </p>
      )}
      {loading && <LoadingState label="Loading pathways" />}
      {!loading && !error && items.length === 0 && (
        <EmptyState
          title="No pathways found"
          description="Create a learning pathway or adjust the search filters."
        />
      )}
      {!loading && items.length > 0 && (
        <>
          <p className="text-label-md text-on-surface-variant">
            Showing {items.length} of {pageData?.count ?? 0} pathways
          </p>
          <section className="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
            {items.map((pathway) => (
              <Card
                key={pathway.id}
                interactive
                className="flex flex-col gap-3 p-5"
              >
                <div className="flex justify-between gap-3">
                  <h2 className="font-headline text-headline-sm font-semibold">
                    {pathway.title}
                  </h2>
                  <Badge tone="primary">{pathway.difficulty}</Badge>
                </div>
                <p className="flex-1 text-body-md text-on-surface-variant">
                  {pathway.short_description || pathway.description}
                </p>
                <div className="flex items-center justify-between border-t border-outline-variant pt-3">
                  <span className="text-label-md text-on-surface-variant">
                    {pathway.course_count} courses ·{" "}
                    {pathway.estimated_duration} min
                  </span>
                  <Link
                    className="rounded px-3 py-2 text-label-md text-primary hover:bg-primary-tint"
                    to={`/pathways/${pathway.slug}`}
                  >
                    Explore
                  </Link>
                </div>
              </Card>
            ))}
          </section>
          <div className="flex justify-center gap-2">
            <Button
              variant="secondary"
              disabled={!pageData?.previous}
              onClick={() => setPage((current) => Math.max(1, current - 1))}
            >
              Previous
            </Button>
            <span className="self-center text-label-md">Page {page}</span>
            <Button
              variant="secondary"
              disabled={!pageData?.next}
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
