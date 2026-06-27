import { Loader2 } from "lucide-react";

import { Card, CardContent } from "@/components/ui/card";
import type { JobStatusName } from "@/types/recovery";

interface ProgressCardProps {
  /** Current job lifecycle state. */
  status: JobStatusName;
  /** Completion percentage (0–100). */
  progress: number;
  /** Candidates tried so far. */
  attempts: number;
  /** Total candidates in the search space, when known. */
  total?: number;
}

/** Human-readable label for each in-flight status. */
const STATUS_LABEL: Record<JobStatusName, string> = {
  queued: "Queued",
  running: "Recovering password...",
  completed: "Completed",
  failed: "Failed",
};

/**
 * Live progress while a recovery job runs: a progress bar plus the current
 * status and attempt count. Driven entirely by polled job state.
 */
export function ProgressCard({
  status,
  progress,
  attempts,
  total,
}: ProgressCardProps) {
  const pct = Math.max(0, Math.min(100, progress));

  return (
    <Card>
      <CardContent className="space-y-4 py-6">
        <div className="flex items-center gap-3">
          <Loader2 className="size-5 shrink-0 animate-spin text-primary" aria-hidden />
          <p className="font-medium">{STATUS_LABEL[status]}</p>
          <span className="ml-auto text-sm font-medium tabular-nums text-muted-foreground">
            {pct}%
          </span>
        </div>

        <div
          className="h-2 w-full overflow-hidden rounded-full bg-muted"
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
        >
          <div
            className="h-full rounded-full bg-primary transition-[width] duration-500 ease-out"
            style={{ width: `${pct}%` }}
          />
        </div>

        <p className="text-sm text-muted-foreground tabular-nums">
          {attempts.toLocaleString("en-US")}
          {total ? ` / ${total.toLocaleString("en-US")}` : ""} attempts tried
        </p>
      </CardContent>
    </Card>
  );
}
