import { useBackendHealth } from "../hooks/useBackendHealth";

export function FoundationPage() {
  const health = useBackendHealth();

  return (
    <section className="rounded-lg border border-outline-variant bg-surface p-6">
      <h1 className="font-headline text-headline-lg text-on-surface">
        Project foundation
      </h1>
      <p className="mt-2 max-w-prose text-body-md text-on-surface-variant">
        The React and Django foundation is ready. Domain screens will be
        implemented in later phases.
      </p>
      <div className="mt-6 rounded-md border border-outline-variant bg-surface-container-low p-4">
        <h2 className="font-title text-title-md">Backend status</h2>
        {health.status === "loading" && (
          <p className="mt-2 text-body-sm text-on-surface-variant">
            Checking...
          </p>
        )}
        {health.status === "connected" && (
          <p className="mt-2 text-body-sm text-tertiary" role="status">
            Connected: {health.data.status}
          </p>
        )}
        {health.status === "error" && (
          <p className="mt-2 text-body-sm text-error" role="alert">
            {health.error}
          </p>
        )}
      </div>
    </section>
  );
}
