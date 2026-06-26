"use client";

import { useCallback, useRef, useState } from "react";
import { FileText, UploadCloud, X } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

/** Maximum accepted upload size, in bytes (25 MB). */
export const MAX_FILE_BYTES = 25 * 1024 * 1024;

interface FileUploaderProps {
  /** Currently selected file, or null when none is chosen. */
  value: File | null;
  /** Called with the chosen file, or null when cleared. */
  onChange: (file: File | null) => void;
  /** Disables interaction (e.g. while a recovery is in flight). */
  disabled?: boolean;
  /** Validation message rendered beneath the drop zone. */
  error?: string;
}

/** Format a byte count as a compact, human-readable size. */
function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/**
 * Drag-and-drop PDF uploader with a browse fallback. Shows the selected
 * filename and allows replacing or removing the file.
 */
export function FileUploader({
  value,
  onChange,
  disabled,
  error,
}: FileUploaderProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const openPicker = useCallback(() => {
    inputRef.current?.click();
  }, []);

  const handleDrop = useCallback(
    (event: React.DragEvent<HTMLDivElement>) => {
      event.preventDefault();
      setIsDragging(false);
      if (disabled) return;
      const dropped = event.dataTransfer.files?.[0];
      if (dropped) onChange(dropped);
    },
    [disabled, onChange],
  );

  if (value) {
    return (
      <div className="space-y-1.5">
        <div className="flex items-center gap-3 rounded-xl border border-border bg-muted/40 p-3">
          <div className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-background ring-1 ring-foreground/10">
            <FileText className="size-4 text-primary" aria-hidden />
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium">{value.name}</p>
            <p className="text-xs text-muted-foreground">
              {formatSize(value.size)}
            </p>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={openPicker}
            disabled={disabled}
          >
            Replace
          </Button>
          <Button
            type="button"
            variant="ghost"
            size="icon-sm"
            aria-label="Remove file"
            onClick={() => onChange(null)}
            disabled={disabled}
          >
            <X className="size-4" aria-hidden />
          </Button>
        </div>
        {error ? <p className="text-sm text-destructive">{error}</p> : null}
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf,.pdf"
          className="sr-only"
          disabled={disabled}
          onChange={(event) => onChange(event.target.files?.[0] ?? null)}
        />
      </div>
    );
  }

  return (
    <div className="space-y-1.5">
      <div
        role="button"
        tabIndex={disabled ? -1 : 0}
        aria-disabled={disabled}
        onClick={openPicker}
        onKeyDown={(event) => {
          if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            openPicker();
          }
        }}
        onDragOver={(event) => {
          event.preventDefault();
          if (!disabled) setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={cn(
          "flex cursor-pointer flex-col items-center justify-center gap-3 rounded-xl border border-dashed border-border px-6 py-10 text-center transition-colors",
          isDragging && "border-primary/60 bg-primary/5",
          disabled && "pointer-events-none opacity-60",
          error && "border-destructive/60",
        )}
      >
        <div className="flex size-11 items-center justify-center rounded-full bg-muted ring-1 ring-foreground/10">
          <UploadCloud className="size-5 text-muted-foreground" aria-hidden />
        </div>
        <div className="space-y-1">
          <p className="text-sm font-medium">Drag &amp; drop your PDF here</p>
          <p className="text-xs text-muted-foreground">or</p>
        </div>
        <Button type="button" variant="outline" size="sm" disabled={disabled}>
          Browse
        </Button>
        <p className="text-xs text-muted-foreground">PDF only · up to 25 MB</p>
      </div>
      {error ? <p className="text-sm text-destructive">{error}</p> : null}
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf,.pdf"
        className="sr-only"
        disabled={disabled}
        onChange={(event) => onChange(event.target.files?.[0] ?? null)}
      />
    </div>
  );
}
