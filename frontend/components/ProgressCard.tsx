import { Loader2 } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";

/** Loading state shown while a recovery request is in flight. */
export function ProgressCard() {
  return (
    <Card>
      <CardContent className="flex flex-col items-center gap-3 py-8 text-center">
        <Loader2 className="size-7 animate-spin text-primary" aria-hidden />
        <div className="space-y-1">
          <p className="font-medium">Recovering password...</p>
          <p className="text-sm text-muted-foreground">
            This can take a moment. Please wait.
          </p>
        </div>
      </CardContent>
    </Card>
  );
}
