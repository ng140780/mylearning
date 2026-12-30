import { useEffect, useState } from "react";

import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Select, Textarea } from "../components/FormControls";
import { StaffOnly } from "../components/StaffOnly";
import { LoadingState } from "../components/States";
import {
  approveAIDraft,
  generateAIContent,
  getAIDrafts,
  getAIStatus,
  importAIDraft,
  previewAIDraft,
  rejectAIDraft,
  updateAIDraft,
  type AIGeneratedDraft,
} from "../services/aiService";

export function AdminAIPage() {
  return <StaffOnly><AdminAIContent /></StaffOnly>;
}

function AdminAIContent() {
  const [status, setStatus] = useState<{ provider: string; model: string | null; api_base_configured: boolean; api_key_configured: boolean; timeout_seconds: number } | null>(null);
  const [drafts, setDrafts] = useState<AIGeneratedDraft[]>([]);
  const [purpose, setPurpose] = useState("course_outline");
  const [instructions, setInstructions] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function reload() {
    const [providerStatus, draftData] = await Promise.all([
      getAIStatus(),
      getAIDrafts(),
    ]);
    setStatus(providerStatus);
    setDrafts(draftData.results);
  }

  useEffect(() => {
    let active = true;
    reload()
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load AI settings"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, []);

  async function generate() {
    setError("");
    setMessage("");
    try {
      await generateAIContent({ purpose, instructions, context: {} });
      await reload();
      setMessage("Draft generated. It remains unpublished until approved and imported.");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to generate content");
    }
  }

  if (loading) return <LoadingState label="Loading AI administration" />;

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">Administration</p>
        <h1 className="font-headline text-headline-lg font-bold">AI content generation</h1>
      </header>
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      {message && <Card className="p-4" role="status">{message}</Card>}

      <Card className="p-5">
        <h2 className="font-headline text-headline-sm">Provider settings</h2>
        {status ? (
          <div className="mt-3 grid gap-2 text-body-sm sm:grid-cols-2">
            <p><strong>Provider:</strong> {status.provider}</p>
            <p><strong>Model:</strong> {status.model || "Not configured"}</p>
            <p><strong>API base:</strong> {status.api_base_configured ? "Configured" : "Not configured"}</p>
            <p><strong>Credential:</strong> {status.api_key_configured ? "Configured" : "Not configured"}</p>
            <p><strong>Timeout:</strong> {status.timeout_seconds}s</p>
          </div>
        ) : <p>No provider status available.</p>}
        <p className="mt-3 text-body-sm text-on-surface-variant">
          Credentials are read only from Django environment variables and are never returned to the browser.
        </p>
      </Card>

      <Card className="grid gap-3 p-5 md:grid-cols-[220px_1fr_auto]">
        <Select aria-label="Generation purpose" value={purpose} onChange={(event) => setPurpose(event.target.value)}>
          <option value="course_outline">Course outline</option>
          <option value="lesson">Lesson</option>
          <option value="quiz">Quiz</option>
          <option value="assignment">Assignment</option>
          <option value="project">Project</option>
          <option value="study_guide">Study guide</option>
          <option value="resource">Resource suggestions</option>
        </Select>
        <Textarea aria-label="Generation instructions" placeholder="Instructions and desired structure" value={instructions} onChange={(event) => setInstructions(event.target.value)} />
        <Button onClick={generate}>Generate draft</Button>
      </Card>

      <section className="grid gap-4">
        {drafts.map((draft) => (
          <DraftEditor
            key={draft.id}
            draft={draft}
            reload={reload}
            setError={setError}
            setMessage={setMessage}
          />
        ))}
        {drafts.length === 0 && <Card className="p-5 text-on-surface-variant">No generated drafts yet.</Card>}
      </section>
    </div>
  );
}

function DraftEditor({
  draft,
  reload,
  setError,
  setMessage,
}: {
  draft: AIGeneratedDraft;
  reload: () => Promise<void>;
  setError: (value: string) => void;
  setMessage: (value: string) => void;
}) {
  const [content, setContent] = useState(JSON.stringify(draft.edited_content || draft.content, null, 2));

  async function save() {
    try {
      const parsed = JSON.parse(content) as Record<string, unknown>;
      await updateAIDraft(draft.id, parsed);
      setMessage("Draft changes saved.");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Invalid draft JSON");
    }
  }

  async function preview() {
    await save();
    const result = await previewAIDraft(draft.id);
    setMessage(result.valid ? "Draft preview is valid." : `Review required: ${result.issues.join(", ")}`);
  }

  async function approve() {
    await approveAIDraft(draft.id);
    setMessage("Draft approved. It is still not published.");
    await reload();
  }

  async function reject() {
    await rejectAIDraft(draft.id);
    setMessage("Draft rejected.");
    await reload();
  }

  async function importDraft() {
    const targetType = "course";
    await importAIDraft(draft.id, targetType as "lesson" | "course");
    setMessage("Approved draft imported as draft content.");
    await reload();
  }

  return (
    <Card className="flex flex-col gap-3 p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-headline text-headline-sm">{draft.title}</h2>
        <Badge tone={draft.status === "approved" ? "success" : "neutral"}>{draft.status}</Badge>
      </div>
      <Textarea aria-label={`Generated draft ${draft.title}`} className="min-h-64 font-mono" value={content} onChange={(event) => setContent(event.target.value)} />
      {draft.validation_issues.length > 0 && <p className="text-body-sm text-error">{draft.validation_issues.join("; ")}</p>}
      <div className="flex flex-wrap gap-2">
        <Button variant="secondary" onClick={save}>Save draft</Button>
        <Button variant="secondary" onClick={preview}>Preview & validate</Button>
        <Button onClick={approve} disabled={draft.status === "rejected" || draft.status === "imported"}>Approve</Button>
        <Button variant="secondary" onClick={reject}>Reject</Button>
        {draft.status === "approved" && <Button onClick={importDraft}>Import draft</Button>}
      </div>
    </Card>
  );
}
