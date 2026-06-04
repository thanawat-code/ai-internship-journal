"use client";

import { ArrowLeft, Pencil, Trash2 } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { toast } from "sonner";

import { JournalForm } from "@/components/journal-form";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { apiErrorMessage } from "@/lib/api";
import { deleteJournal, getJournal, updateJournal } from "@/lib/services";
import { formatDate } from "@/lib/utils";
import type { Journal, JournalInput } from "@/types";

export default function JournalDetailPage() {
  const params = useParams<{ id: string }>();
  const id = Number(params.id);
  const router = useRouter();

  const [journal, setJournal] = useState<Journal | null>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    getJournal(id)
      .then(setJournal)
      .catch((error) => toast.error(apiErrorMessage(error, "Entry not found")))
      .finally(() => setLoading(false));
  }, [id]);

  const onUpdate = async (values: JournalInput) => {
    setSubmitting(true);
    try {
      const updated = await updateJournal(id, values);
      setJournal(updated);
      setEditing(false);
      toast.success("Entry updated.");
    } catch (error) {
      toast.error(apiErrorMessage(error, "Could not update entry"));
    } finally {
      setSubmitting(false);
    }
  };

  const onDelete = async () => {
    if (!confirm("Delete this entry? This cannot be undone.")) return;
    try {
      await deleteJournal(id);
      toast.success("Entry deleted.");
      router.push("/journal");
    } catch (error) {
      toast.error(apiErrorMessage(error, "Could not delete entry"));
    }
  };

  if (loading) {
    return <Skeleton className="h-64 w-full max-w-2xl" />;
  }

  if (!journal) {
    return (
      <div className="space-y-4">
        <p className="text-muted-foreground">This journal entry was not found.</p>
        <Link href="/journal" className={buttonVariants({ variant: "outline" })}>
          Back to journal
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <Link
          href="/journal"
          className={buttonVariants({ variant: "ghost", size: "sm" })}
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </Link>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => setEditing((v) => !v)}>
            <Pencil className="h-4 w-4" />
            {editing ? "Cancel" : "Edit"}
          </Button>
          <Button variant="destructive" size="sm" onClick={onDelete}>
            <Trash2 className="h-4 w-4" />
            Delete
          </Button>
        </div>
      </div>

      {editing ? (
        <Card>
          <CardHeader>
            <CardTitle>Edit entry</CardTitle>
          </CardHeader>
          <CardContent>
            <JournalForm
              defaultValues={{
                title: journal.title,
                content: journal.content,
                date: journal.date,
                hours: journal.hours,
                category: journal.category,
                tags: journal.tags.map((t) => t.name),
              }}
              submitting={submitting}
              submitLabel="Save changes"
              onSubmit={onUpdate}
            />
          </CardContent>
        </Card>
      ) : (
        <>
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between gap-2">
                <CardTitle className="text-2xl">{journal.title}</CardTitle>
                <Badge>{journal.category}</Badge>
              </div>
              <p className="text-sm text-muted-foreground">
                {formatDate(journal.date)} · {journal.hours}h
              </p>
            </CardHeader>
            <CardContent className="whitespace-pre-wrap text-sm">
              {journal.content}
            </CardContent>
          </Card>

          {journal.summary && (
            <Card>
              <CardHeader>
                <CardTitle className="text-base">AI Summary</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <div>
                  <p className="font-medium">Short summary</p>
                  <p className="text-muted-foreground">{journal.summary.short_summary}</p>
                </div>
                <div>
                  <p className="font-medium">Professional report</p>
                  <p className="text-muted-foreground">
                    {journal.summary.professional_summary}
                  </p>
                </div>
              </CardContent>
            </Card>
          )}

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Skills</CardTitle>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-1.5">
                {journal.skills.length ? (
                  journal.skills.map((s) => (
                    <Badge key={s.id} className="bg-primary/10 text-primary">
                      {s.name}
                    </Badge>
                  ))
                ) : (
                  <p className="text-sm text-muted-foreground">None detected.</p>
                )}
              </CardContent>
            </Card>
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Tags</CardTitle>
              </CardHeader>
              <CardContent className="flex flex-wrap gap-1.5">
                {journal.tags.length ? (
                  journal.tags.map((t) => <Badge key={t.id}>{t.name}</Badge>)
                ) : (
                  <p className="text-sm text-muted-foreground">None.</p>
                )}
              </CardContent>
            </Card>
          </div>
        </>
      )}
    </div>
  );
}
