import { useEffect, useState } from "react";

import { Card } from "../components/Card";
import { Button } from "../components/Button";
import { Input } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { getResources } from "../services/resourceService";
import type { LearningResource, PaginatedResponse } from "../types/course";
import { createBookmark } from "../services/personalService";
import { Select } from "../components/FormControls";

export function ResourcesPage() {
  const [pageData, setPageData] =
    useState<PaginatedResponse<LearningResource> | null>(null);
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(1);
  const [category, setCategory] = useState("");
  const [tag, setTag] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getResources({ search, page, category, tag })
      .then((response) => active && setPageData(response))
      .catch((cause: unknown) => {
        if (active) {
          setError(
            cause instanceof Error
              ? cause.message
              : "Unable to load resources.",
          );
        }
      })
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [search, page, category, tag]);

  function updateSearch(value: string) {
    setError("");
    setLoading(true);
    setPage(1);
    setSearch(value);
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">
          Learning library
        </p>
        <h1 className="font-headline text-headline-lg font-bold">
          Learning resources
        </h1>
        <p className="mt-1 text-body-md text-on-surface-variant">
          Browse resources attached to published courses and lessons.
        </p>
      </header>
      <Card className="p-4">
        <div className="grid gap-3 md:grid-cols-[1fr_180px_180px]">
          <Input
            type="search"
            aria-label="Search learning resources"
            placeholder="Search resources"
            value={search}
            onChange={(event) => updateSearch(event.target.value)}
          />
          <Select aria-label="Filter resources by category" value={category} onChange={(event) => { setPage(1); setCategory(event.target.value); }}>
            <option value="">All categories</option>
            <option value="Reference">Reference</option>
            <option value="Practice">Practice</option>
            <option value="Tools">Tools</option>
            <option value="Documentation">Documentation</option>
          </Select>
          <Input aria-label="Filter resources by tag" placeholder="Filter tag" value={tag} onChange={(event) => { setPage(1); setTag(event.target.value); }} />
        </div>
      </Card>
      {loading && <LoadingState label="Loading learning resources" />}
      {error && (
        <Card className="border-error bg-error-container p-4" role="alert">
          {error}
        </Card>
      )}
      {!loading && !error && pageData?.results.length === 0 && (
        <EmptyState
          title="No resources found"
          description="Try a different search, or check back after resources are added to published learning content."
        />
      )}
      {!loading && !error && pageData && pageData.results.length > 0 && (
        <>
          <p className="text-label-md text-on-surface-variant">
            Showing {pageData.results.length} of {pageData.count} resources
          </p>
          <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {pageData.results.map((resource) => {
              const href = resource.external_url || resource.file_url;
              return (
                <Card key={resource.id} className="flex flex-col gap-3 p-5">
                  <p className="text-label-md uppercase tracking-wide text-primary">
                    {resource.resource_type}
                  </p>
                  <h2 className="font-headline text-headline-sm font-semibold">
                    {resource.title}
                  </h2>
                  <p className="flex-1 text-body-sm text-on-surface-variant">
                    {resource.description || "No description provided."}
                  </p>
                  {href ? (
                    <a
                      href={href}
                      target="_blank"
                      rel="noreferrer"
                      className="text-label-md font-semibold text-primary underline"
                    >
                      Open resource
                    </a>
                  ) : (
                    <p className="text-body-sm text-on-surface-variant">
                      This resource has no file or external link.
                    </p>
                  )}
                  <Button
                    variant="secondary"
                    onClick={async () => {
                      try {
                        await createBookmark("resource", resource.id);
                      } catch (cause) {
                        setError(
                          cause instanceof Error
                            ? cause.message
                            : "Unable to bookmark this resource.",
                        );
                      }
                    }}
                  >
                    Bookmark
                  </Button>
                </Card>
              );
            })}
          </section>
          <div className="flex justify-center gap-2">
            <Button
              variant="secondary"
              disabled={!pageData.previous}
              onClick={() => {
                setLoading(true);
                setPage((current) => Math.max(1, current - 1));
              }}
            >
              Previous
            </Button>
            <span className="self-center text-label-md">Page {page}</span>
            <Button
              variant="secondary"
              disabled={!pageData.next}
              onClick={() => {
                setLoading(true);
                setPage((current) => current + 1);
              }}
            >
              Next
            </Button>
          </div>
        </>
      )}
    </div>
  );
}
