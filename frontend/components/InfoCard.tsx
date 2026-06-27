import { Info } from "lucide-react";

import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

interface InfoCardProps {
  /** Headline shown at the top of the alert. */
  title?: string;
  /** Supporting message explaining the status. */
  message: string;
}

/**
 * Informational alert displayed when an uploaded PDF is already accessible
 * and does not require password recovery.
 */
export function InfoCard({
  title = "No Password Protection Required",
  message,
}: InfoCardProps) {
  return (
    <Alert className="border-blue-500/30 bg-blue-50/50 dark:bg-blue-950/20">
      <Info className="size-4 text-blue-600 dark:text-blue-400" aria-hidden />
      <AlertTitle className="text-blue-900 dark:text-blue-300">{title}</AlertTitle>
      <AlertDescription className="text-blue-800/90 dark:text-blue-400/90">
        {message}
      </AlertDescription>
    </Alert>
  );
}
