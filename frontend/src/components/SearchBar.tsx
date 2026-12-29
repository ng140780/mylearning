import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Input } from "./FormControls";

export function SearchBar() {
  const [query, setQuery] = useState("");
  const navigate = useNavigate();

  function submitSearch(event: FormEvent) {
    event.preventDefault();
    if (query.trim())
      navigate(`/courses?search=${encodeURIComponent(query.trim())}`);
  }

  return (
    <form
      className="relative hidden w-64 items-center md:flex lg:w-80"
      role="search"
      onSubmit={submitSearch}
    >
      <label htmlFor="global-search" className="sr-only">
        Search courses, modules, or resources
      </label>
      <span
        className="material-symbols-outlined pointer-events-none absolute left-3 text-[18px] text-outline"
        aria-hidden="true"
      >
        search
      </span>
      <Input
        id="global-search"
        type="search"
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder="Search courses, modules, or resources..."
        className="bg-surface-container-low pl-9"
      />
    </form>
  );
}
