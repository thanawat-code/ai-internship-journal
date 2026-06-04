"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { CATEGORIES, type JournalInput } from "@/types";

const schema = z.object({
  title: z.string().min(1, "Title is required"),
  content: z.string().min(1, "Description is required"),
  date: z.string().min(1, "Date is required"),
  hours: z.coerce.number().min(0).max(24),
  category: z.enum(CATEGORIES),
  tags: z.string().optional(),
});

type FormValues = z.input<typeof schema>;

export interface JournalFormProps {
  defaultValues?: Partial<JournalInput>;
  submitting?: boolean;
  submitLabel?: string;
  onSubmit: (values: JournalInput) => void;
}

export function JournalForm({
  defaultValues,
  submitting,
  submitLabel = "Save entry",
  onSubmit,
}: JournalFormProps) {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      title: defaultValues?.title ?? "",
      content: defaultValues?.content ?? "",
      date: defaultValues?.date ?? new Date().toISOString().slice(0, 10),
      hours: defaultValues?.hours ?? 8,
      category: defaultValues?.category ?? "Development",
      tags: defaultValues?.tags?.join(", ") ?? "",
    },
  });

  const submit = (values: FormValues) => {
    onSubmit({
      title: values.title,
      content: values.content,
      date: values.date,
      hours: Number(values.hours),
      category: values.category,
      tags: (values.tags ?? "")
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean),
    });
  };

  return (
    <form onSubmit={handleSubmit(submit)} className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="title">Title</Label>
        <Input id="title" {...register("title")} />
        {errors.title && <p className="text-sm text-destructive">{errors.title.message}</p>}
      </div>

      <div className="space-y-2">
        <Label htmlFor="content">Description</Label>
        <Textarea id="content" rows={6} {...register("content")} />
        {errors.content && (
          <p className="text-sm text-destructive">{errors.content.message}</p>
        )}
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="space-y-2">
          <Label htmlFor="date">Date</Label>
          <Input id="date" type="date" {...register("date")} />
          {errors.date && <p className="text-sm text-destructive">{errors.date.message}</p>}
        </div>
        <div className="space-y-2">
          <Label htmlFor="hours">Hours worked</Label>
          <Input id="hours" type="number" step="0.5" {...register("hours")} />
          {errors.hours && (
            <p className="text-sm text-destructive">{errors.hours.message}</p>
          )}
        </div>
        <div className="space-y-2">
          <Label htmlFor="category">Category</Label>
          <Select id="category" {...register("category")}>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </Select>
        </div>
      </div>

      <div className="space-y-2">
        <Label htmlFor="tags">Tags (comma separated)</Label>
        <Input id="tags" placeholder="onboarding, setup" {...register("tags")} />
        <p className="text-xs text-muted-foreground">
          The AI will also generate tags and skills automatically.
        </p>
      </div>

      <Button type="submit" disabled={submitting}>
        {submitting ? "Saving..." : submitLabel}
      </Button>
    </form>
  );
}
