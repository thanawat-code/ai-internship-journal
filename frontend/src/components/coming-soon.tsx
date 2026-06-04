import { Sparkles } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";

export function ComingSoon({
  title,
  description,
  phase,
}: {
  title: string;
  description: string;
  phase: string;
}) {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">{title}</h1>
        <p className="text-muted-foreground">{description}</p>
      </div>
      <Card>
        <CardContent className="flex flex-col items-center gap-3 py-16 text-center">
          <div className="rounded-full bg-primary/10 p-3">
            <Sparkles className="h-6 w-6 text-primary" />
          </div>
          <p className="font-medium">Coming in {phase}</p>
          <p className="max-w-md text-sm text-muted-foreground">
            This AI-powered feature is wired into the backend through a
            provider-agnostic interface and will be enabled once the AI layer is
            connected.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
