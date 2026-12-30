import { useEffect, useState } from "react";

import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Input, Textarea } from "../components/FormControls";
import { EmptyState, LoadingState } from "../components/States";
import { deleteNote, getNotes, updateNote, type LessonNote } from "../services/personalService";
import { useCurrentSession } from "../hooks/useCurrentSession";
import { deleteBookmark, getBookmarks } from "../services/personalService";

export function NotesPage() {
  const { session, isLoading: sessionLoading } = useCurrentSession();
  const [notes, setNotes] = useState<LessonNote[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [bookmarks, setBookmarks] = useState<Array<{ id: number; target_title: string; target_href: string | null }>>([]);

  useEffect(() => {
    if (sessionLoading || !session?.authenticated) return;
    let active = true;
    getNotes(search)
      .then((response) => active && setNotes(response.results))
      .catch((cause) => active && setError(cause instanceof Error ? cause.message : "Unable to load notes"))
      .finally(() => active && setLoading(false));
    return () => { active = false; };
  }, [search, sessionLoading, session]);

  useEffect(() => {
    if (sessionLoading || !session?.authenticated) return;
    let active = true;
    getBookmarks()
      .then((response) => active && setBookmarks(response.results))
      .catch(() => undefined);
    return () => { active = false; };
  }, [sessionLoading, session]);

  async function save(note: LessonNote) {
    await updateNote(note.id, { title: note.title, body: note.body });
  }

  async function remove(id: number) {
    await deleteNote(id);
    setNotes((current) => current.filter((note) => note.id !== id));
  }

  return (
    <div className="flex flex-col gap-6">
      <header><p className="text-label-md uppercase tracking-wide text-primary">Personal learning</p><h1 className="font-headline text-headline-lg font-bold">Notes</h1></header>
      {!sessionLoading && !session?.authenticated && <Card className="p-5" role="alert">Sign in to view and manage your lesson notes.</Card>}
      {session?.authenticated && <>
        <Card className="p-5">
          <h2 className="font-headline text-headline-sm">Bookmark library</h2>
          {bookmarks.length ? (
            <ul className="mt-3 divide-y divide-surface-container-high">
              {bookmarks.map((bookmark) => (
                <li key={bookmark.id} className="flex flex-wrap items-center justify-between gap-2 py-3">
                  {bookmark.target_href ? <a className="font-semibold text-primary hover:underline" href={bookmark.target_href}>{bookmark.target_title}</a> : <span>{bookmark.target_title}</span>}
                  <Button variant="secondary" onClick={async () => { await deleteBookmark(bookmark.id); setBookmarks((current) => current.filter((item) => item.id !== bookmark.id)); }}>Remove</Button>
                </li>
              ))}
            </ul>
          ) : <p className="mt-2 text-body-sm text-on-surface-variant">No bookmarks yet.</p>}
        </Card>
        <Card className="p-4"><Input aria-label="Search notes" type="search" placeholder="Search notes" value={search} onChange={(event) => { setLoading(true); setSearch(event.target.value); }} /></Card>
        {loading && <LoadingState label="Loading notes" />}
        {error && <Card className="border-error bg-error-container p-4" role="alert">{error}</Card>}
        {!loading && !error && notes.length === 0 && <EmptyState title="No notes found" description="Open a lesson to add and review your notes." />}
        {!loading && <section className="grid gap-4">{notes.map((note) => (
          <Card key={note.id} className="flex flex-col gap-3 p-5">
            <p className="text-label-md text-primary">{note.lesson_title}</p>
            <Input aria-label={`Note title for ${note.lesson_title}`} value={note.title} onChange={(event) => setNotes((current) => current.map((item) => item.id === note.id ? {...item, title: event.target.value} : item))} />
            <Textarea aria-label={`Note text for ${note.lesson_title}`} value={note.body} onChange={(event) => setNotes((current) => current.map((item) => item.id === note.id ? {...item, body: event.target.value} : item))} />
            <div className="flex gap-2"><Button onClick={() => save(note)}>Save note</Button><Button variant="secondary" onClick={() => remove(note.id)}>Delete</Button></div>
          </Card>
        ))}</section>}
      </>}
    </div>
  );
}
