"use client";

import { useTheme } from "next-themes";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const THEMES = ["light", "dark", "system"] as const;

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => setMounted(true), []);

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-muted-foreground">Customize your experience.</p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Appearance</CardTitle>
        </CardHeader>
        <CardContent className="flex gap-2">
          {THEMES.map((t) => (
            <Button
              key={t}
              variant={mounted && theme === t ? "default" : "outline"}
              size="sm"
              className="capitalize"
              onClick={() => setTheme(t)}
            >
              {t}
            </Button>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}
