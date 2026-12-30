import { useEffect, useState } from "react";

import { Badge } from "../components/Badge";
import { Card } from "../components/Card";
import { Input, Select } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { globalSearch, type SearchResult } from "../services/personalService";

export function GlobalSearchPage() {
  const [query, setQuery] = useState("");
  const [type, setType] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!query.trim()) { setResults([]); return; }
    const timeout = window.setTimeout(() => {
      let active = true;
      setLoading(true);
      globalSearch(query, type)
        .then((response) => active && setResults(response.results))
        .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Search failed"))
        .finally(() => active && setLoading(false));
      return () => { active = false; };
    }, 250);
    return () => window.clearTimeout(timeout);
  }, [query, type]);

  return (
    <div className="flex flex-col gap-6">
      <header><p className="text-label-md uppercase tracking-wide text-primary">Discover</p><h1 className="font-headline text-headline-lg font-bold">Global search</h1></header>
      <Card className="grid gap-3 p-4 md:grid-cols-[1fr_220px]"><Input aria-label="Search all learning content" type="search" placeholder="Search courses, lessons, resources and notes" value={query} onChange={(event) => { setError(""); setQuery(event.target.value); }} /><Select aria-label="Filter search result type" value={type} onChange={(event) => setType(event.target.value)}><option value="">All types</option><option value="course">Courses</option><option value="lesson">Lessons</option><option value="pathway">Pathways</option><option value="programme">Programme</option><option value="resource">Resources</option><option value="activity">Activities</option><option value="note">Notes</option></Select></Card>
      {loading && <LoadingState label="Searching" />}
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {!loading && query && results.length === 0 && <EmptyState title="No search results" description="Try another term or result type." />}
      {!loading && results.length > 0 && <section className="grid gap-3">{results.map((result, index) => (
        <Card key={`${result.type}-${index}`} className="flex flex-wrap items-start justify-between gap-3 p-5">
          <div><Badge tone="neutral">{result.type}</Badge><h2 className="mt-2 font-headline text-headline-sm">{result.href && result.href !== "/resources" ? <a className="hover:text-primary" href={result.href}>{result.title}</a> : result.title}</h2><p className="mt-1 text-body-sm text-on-surface-variant">{result.description || "No description."}</p></div>
        </Card>
      ))}</section>}
    </div>
  );
}
