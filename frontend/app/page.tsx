"use client";

import { useCallback, useEffect, useState } from "react";

import { Header } from "@/components/Header";
import { RecoveryForm } from "@/components/RecoveryForm";
import { ProgressCard } from "@/components/ProgressCard";
import { ResultCard } from "@/components/ResultCard";
import { ErrorCard } from "@/components/ErrorCard";
import { InfoCard } from "@/components/InfoCard";
import { Card, CardContent } from "@/components/ui/card";
import { getJobStatus, startRecovery } from "@/lib/api";
import type { JobStatus, RecoveryRequest } from "@/types/recovery";

/** How often to poll a running job, in milliseconds. */
const POLL_INTERVAL_MS = 1000;

/** Discriminated state of the recovery interaction. */
type RecoveryState =
  | { status: "idle" }
  | { status: "starting" }
  | { status: "polling"; jobId: string; job: JobStatus }
  | { status: "success"; job: JobStatus }
  | { status: "not_encrypted"; message: string }
  | { status: "failed"; message: string }
  | { status: "error"; message: string };

export default function Home() {
  const [state, setState] = useState<RecoveryState>({ status: "idle" });
  // The form is locked while a request is starting or a job is in flight.
  const isLoading = state.status === "starting" || state.status === "polling";

  const jobId = state.status === "polling" ? state.jobId : null;

  // Poll the active job once per second; stops automatically when the job
  // reaches a terminal state or the effect is torn down (new run / unmount).
  useEffect(() => {
    if (!jobId) return;

    let cancelled = false;

    const poll = async () => {
      try {
        const job = await getJobStatus(jobId);
        if (cancelled) return;

        if (job.status === "completed") {
          setState({ status: "success", job });
        } else if (job.status === "failed") {
          setState({
            status: "failed",
            message: job.message ?? "Password not found.",
          });
        } else {
          // queued / running: keep the latest progress on screen.
          setState({ status: "polling", jobId, job });
        }
      } catch (error) {
        if (cancelled) return;
        const message =
          error instanceof Error
            ? error.message
            : "Lost contact with the recovery service.";
        setState({ status: "error", message });
      }
    };

    const interval = window.setInterval(poll, POLL_INTERVAL_MS);
    void poll(); // fetch immediately so progress appears without a 1s delay

    return () => {
      cancelled = true;
      window.clearInterval(interval);
    };
  }, [jobId]);

  const handleSubmit = useCallback(
    async (file: File, request: RecoveryRequest) => {
      // Clear any previous outcome before starting a new run.
      setState({ status: "starting" });
      try {
        const res = await startRecovery(file, request);
        if (!res.isEncrypted) {
          setState({
            status: "not_encrypted",
            message:
              res.message ??
              "This PDF is not password protected. No recovery is required.",
          });
        } else if (res.jobId) {
          setState({
            status: "polling",
            jobId: res.jobId,
            job: { status: "queued", progress: 0, attempts: 0 },
          });
        } else {
          setState({
            status: "error",
            message: "Failed to start recovery job.",
          });
        }
      } catch (error) {
        const message =
          error instanceof Error
            ? error.message
            : "An unexpected error occurred. Please try again.";
        setState({ status: "error", message });
      }
    },
    [],
  );

  return (
    <main className="flex min-h-dvh flex-col items-center justify-center bg-muted/30 px-4 py-10">
      <div className="w-full max-w-lg space-y-6">
        <Header />

        <Card>
          <CardContent>
            <RecoveryForm onSubmit={handleSubmit} isLoading={isLoading} />
          </CardContent>
        </Card>

        {state.status === "starting" ? (
          <ProgressCard status="queued" progress={0} attempts={0} />
        ) : null}

        {state.status === "polling" ? (
          <ProgressCard
            status={state.job.status}
            progress={state.job.progress ?? 0}
            attempts={state.job.attempts ?? 0}
            total={state.job.total}
          />
        ) : null}

        {state.status === "success" ? (
          <ResultCard result={state.job} />
        ) : null}

        {state.status === "not_encrypted" ? (
          <InfoCard message={state.message} />
        ) : null}

        {state.status === "failed" ? (
          state.message === "Password not found." ? (
            <ErrorCard
              title="No matching password found."
              message="Try another year range or double-check the prefix."
            />
          ) : (
            <ErrorCard title="Recovery failed" message={state.message} />
          )
        ) : null}

        {state.status === "error" ? (
          <ErrorCard title="Recovery failed" message={state.message} />
        ) : null}

        <p className="text-center text-xs text-muted-foreground">
          For authorized recovery of documents you own only.
        </p>
      </div>
    </main>
  );
}
