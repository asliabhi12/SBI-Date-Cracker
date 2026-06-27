"use client";

import { useState } from "react";
import { Check, Copy, ShieldCheck } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import type { JobStatus } from "@/types/recovery";

interface ResultCardProps {
  /** A completed job carrying the recovered password and metadata. */
  result: JobStatus;
}

/** Format an ISO date string (YYYY-MM-DD) as e.g. "15 Jul 1984". */
function formatDate(iso: string): string {
  const parsed = new Date(`${iso}T00:00:00`);
  if (Number.isNaN(parsed.getTime())) return iso;
  return parsed.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

/** A single labelled value within the result grid. */
function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="space-y-1">
      <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
        {label}
      </p>
      <p className="text-sm font-medium">{value}</p>
    </div>
  );
}

/** Success card showing the recovered password and metadata with a copy action. */
export function ResultCard({ result }: ResultCardProps) {
  const [copied, setCopied] = useState(false);

  const copyPassword = async () => {
    try {
      await navigator.clipboard.writeText(result.password ?? "");
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-emerald-600">
          <ShieldCheck className="size-5" aria-hidden />
          Password Found
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-5">
        <div className="space-y-1">
          <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            Password
          </p>
          <p className="break-all rounded-lg bg-muted px-3 py-2 font-mono text-base font-semibold">
            {result.password}
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <Field label="Birth Date" value={formatDate(result.date ?? "")} />
          <Field
            label="Attempts"
            value={(result.attempts ?? 0).toLocaleString("en-US")}
          />
          <Field
            label="Elapsed Time"
            value={`${(result.elapsed ?? 0).toFixed(2)} sec`}
          />
        </div>

        <Button
          type="button"
          variant={copied ? "secondary" : "default"}
          className="w-full"
          onClick={copyPassword}
        >
          {copied ? (
            <>
              <Check className="size-4" aria-hidden />
              Copied!
            </>
          ) : (
            <>
              <Copy className="size-4" aria-hidden />
              Copy Password
            </>
          )}
        </Button>
      </CardContent>
    </Card>
  );
}
