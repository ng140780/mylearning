import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <section className="rounded-lg border border-outline-variant bg-surface p-6">
      <h1 className="font-headline text-headline-md">Page not found</h1>
      <Link className="mt-4 inline-block text-primary" to="/dashboard">
        Return to project foundation
      </Link>
    </section>
  );
}
