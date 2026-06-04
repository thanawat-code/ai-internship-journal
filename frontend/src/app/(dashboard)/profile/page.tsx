"use client";

import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { apiErrorMessage } from "@/lib/api";
import { getMe, updateMe } from "@/lib/services";
import { useAuthStore } from "@/store/auth-store";
import type { User } from "@/types";

type ProfileForm = {
  name: string;
  university: string;
  company: string;
  position: string;
  internship_start: string;
  internship_end: string;
};

export default function ProfilePage() {
  const setUser = useAuthStore((s) => s.setUser);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const { register, handleSubmit, reset } = useForm<ProfileForm>();

  useEffect(() => {
    getMe()
      .then((user) => {
        setUser(user);
        reset({
          name: user.name ?? "",
          university: user.university ?? "",
          company: user.company ?? "",
          position: user.position ?? "",
          internship_start: user.internship_start ?? "",
          internship_end: user.internship_end ?? "",
        });
      })
      .catch((error) => toast.error(apiErrorMessage(error, "Failed to load profile")))
      .finally(() => setLoading(false));
  }, [reset, setUser]);

  const onSubmit = async (values: ProfileForm) => {
    setSaving(true);
    try {
      const payload: Partial<User> = {
        name: values.name,
        university: values.university || null,
        company: values.company || null,
        position: values.position || null,
        internship_start: values.internship_start || null,
        internship_end: values.internship_end || null,
      };
      const updated = await updateMe(payload);
      setUser(updated);
      toast.success("Profile updated.");
    } catch (error) {
      toast.error(apiErrorMessage(error, "Could not update profile"));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Profile</h1>
        <p className="text-muted-foreground">Manage your internship details.</p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Account</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <Skeleton className="h-48 w-full" />
          ) : (
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="name">Name</Label>
                <Input id="name" {...register("name")} />
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label htmlFor="university">University</Label>
                  <Input id="university" {...register("university")} />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="company">Company</Label>
                  <Input id="company" {...register("company")} />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="position">Position</Label>
                  <Input id="position" {...register("position")} />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="internship_start">Start date</Label>
                  <Input id="internship_start" type="date" {...register("internship_start")} />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="internship_end">End date</Label>
                  <Input id="internship_end" type="date" {...register("internship_end")} />
                </div>
              </div>
              <Button type="submit" disabled={saving}>
                {saving ? "Saving..." : "Save profile"}
              </Button>
            </form>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
