import { AlertTriangle } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

interface ErrorCardProps {
  /** Headline shown in bold at the top of the alert. */
  title: string;
  /** Supporting message; falls back to a generic hint when omitted. */
  message?: string;
}

/**
 * Destructive alert used for both "password not found" outcomes and
 * validation / server errors surfaced by the backend.
 */
export function ErrorCard({ title, message }: ErrorCardProps) {
  return (
    <Alert variant="destructive">
      <AlertTriangle aria-hidden />
      <AlertTitle>{title}</AlertTitle>
      {message ? <AlertDescription>{message}</AlertDescription> : null}
    </Alert>
  );
}
