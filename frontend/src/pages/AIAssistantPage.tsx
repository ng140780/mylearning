import { useEffect, useState } from "react";

import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Textarea } from "../components/FormControls";
import { LoadingState } from "../components/States";
import { useCurrentSession } from "../hooks/useCurrentSession";
import {
  createAIConversation,
  sendAIMessage,
  type AIConversation,
} from "../services/aiService";

export function AIAssistantPage() {
  const { session, isLoading } = useCurrentSession();
  const [conversation, setConversation] = useState<AIConversation | null>(null);
  const [message, setMessage] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (isLoading || !session?.authenticated) return;
    createAIConversation(null, "Learning assistant")
      .then(setConversation)
      .catch((cause) => setError(cause instanceof Error ? cause.message : "Unable to start assistant"));
  }, [isLoading, session]);

  async function send() {
    if (!conversation || !message.trim()) return;
    setSending(true);
    setError("");
    try {
      const response = await sendAIMessage(conversation.id, message);
      setConversation((current) => current ? {
        ...current,
        messages: [...current.messages, {
          id: response.message.id,
          role: "user",
          content: message,
          grounding: {},
          provider_metadata: {},
        }, response.message],
      } : current);
      setMessage("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Unable to send message");
    } finally {
      setSending(false);
    }
  }

  if (isLoading) return <LoadingState label="Loading AI assistant" />;
  if (!session?.authenticated) {
    return <Card className="p-5" role="alert"><h1 className="font-headline text-headline-lg font-bold">AI learning assistant</h1><p className="mt-2">Sign in to use the optional learning assistant.</p></Card>;
  }

  return (
    <div className="flex flex-col gap-6">
      <header>
        <p className="text-label-md uppercase tracking-wide text-primary">Learning support</p>
        <h1 className="font-headline text-headline-lg font-bold">AI learning assistant</h1>
        <p className="mt-1 text-body-md text-on-surface-variant">Assistant answers may distinguish course-grounded material from general AI knowledge.</p>
      </header>
      {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
      <Card className="flex min-h-72 flex-col gap-3 p-5">
        {conversation?.messages.map((item) => (
          <div key={`${item.role}-${item.id}`} className={item.role === "user" ? "ml-auto max-w-[80%] rounded bg-primary-tint p-3" : "mr-auto max-w-[80%] rounded bg-surface-container-low p-3"}>
            <div className="mb-1 flex items-center gap-2"><Badge tone={item.role === "assistant" ? "primary" : "neutral"}>{item.role}</Badge>{item.role === "assistant" && Boolean(item.grounding?.grounded) && <Badge tone="success">Course-grounded</Badge>}</div>
            <p className="whitespace-pre-wrap text-body-md">{item.content}</p>
          </div>
        ))}
        {!conversation?.messages.length && <p className="m-auto text-body-md text-on-surface-variant">Ask a question about the course or general learning topic.</p>}
      </Card>
      <Card className="grid gap-3 p-4 md:grid-cols-[1fr_auto]">
        <Textarea aria-label="Ask the AI assistant" placeholder="Ask a question" value={message} onChange={(event) => setMessage(event.target.value)} />
        <Button disabled={sending || !conversation} onClick={send}>{sending ? "Sending…" : "Send"}</Button>
      </Card>
    </div>
  );
}
