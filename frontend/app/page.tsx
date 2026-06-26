"use client";

import { useState } from "react";

import { Header } from "@/components/Header";
import { RecoveryForm } from "@/components/RecoveryForm";
import { ProgressCard } from "@/components/ProgressCard";
import { ResultCard } from "@/components/ResultCard";
import { ErrorCard } from "@/components/ErrorCard";
import { Card, CardContent } from "@/components/ui/card";
import { recoverPassword } from "@/lib/api";
import type { RecoveryRequest, RecoverySuccess } from "@/types/recovery";

/** Discriminated state of the recovery interaction. */
type RecoveryState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "success"; result: RecoverySuccess }
  | { status: "not-found" }
  | { status: "error"; message: string };

export default function Home() {
  const [state, setState] = useState<RecoveryState>({ status: "idle" });
  const isLoading = state.status === "loading";

  const handleSubmit = async (file: File, request: RecoveryRequest) => {
    // Clear any previous outcome before starting a new run.
    setState({ status: "loading" });

    try {
      const response = await recoverPassword(file, request);
      if (response.success) {
        setState({ status: "success", result: response });
      } else {
        setState({ status: "not-found" });
      }
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "An unexpected error occurred. Please try again.";
      setState({ status: "error", message });
    }
  };

  return (
    <main className="flex min-h-dvh flex-col items-center justify-center bg-muted/30 px-4 py-10">
      <div className="w-full max-w-lg space-y-6">
        <Header />

        <Card>
          <CardContent>
            <RecoveryForm onSubmit={handleSubmit} isLoading={isLoading} />
          </CardContent>
        </Card>

        {state.status === "loading" ? <ProgressCard /> : null}

        {state.status === "success" ? (
          <ResultCard result={state.result} />
        ) : null}

        {state.status === "not-found" ? (
          <ErrorCard
            title="No matching password found."
            message="Try another year range or double-check the prefix."
          />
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
