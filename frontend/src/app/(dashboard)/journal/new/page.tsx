"use client";

import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { toast } from "sonner";

import { JournalForm } from "@/components/journal-form";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiErrorMessage } from "@/lib/api";
import { createJournal } from "@/lib/services";
import type { JournalInput } from "@/types";

export default function NewJournalPage() {
  const router = useRouter();
  const [submitting, setSubmitting] = useState(false);

  const onSubmit = async (values: JournalInput) => {
    setSubmitting(true);
    try {
      const journal = await createJournal(values);
      toast.success("Entry created — AI summary generated.");
      router.push(`/journal/${journal.id}`);
    } catch (error) {
      toast.error(apiErrorMessage(error, "Could not create entry"));
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <Link
        href="/journal"
        className={buttonVariants({ variant: "ghost", size: "sm" })}
      >
        <ArrowLeft className="h-4 w-4" />
        Back
      </Link>
      <Card>
        <CardHeader>
          <CardTitle>New journal entry</CardTitle>
        </CardHeader>
        <CardContent>
          <JournalForm
            submitting={submitting}
            submitLabel="Create entry"
            onSubmit={onSubmit}
          />
        </CardContent>
      </Card>
    </div>
  );
}
