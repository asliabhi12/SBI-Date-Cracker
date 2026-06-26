"use client";

import { Controller, useForm } from "react-hook-form";
import { KeyRound, Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { FileUploader, MAX_FILE_BYTES } from "@/components/FileUploader";
import type { RecoveryRequest } from "@/types/recovery";

/** Internal shape of the form fields managed by React Hook Form. */
interface RecoveryFormValues {
  file: File | null;
  prefix: string;
  startYear: string;
  endYear: string;
}

interface RecoveryFormProps {
  /** Called with a validated file and request once the form passes checks. */
  onSubmit: (file: File, request: RecoveryRequest) => void;
  /** True while a recovery request is in flight; disables the form. */
  isLoading: boolean;
}

/** Accept only positive integer years within the engine's supported range. */
const YEAR_PATTERN = /^\d{4}$/;

/** Validate a single uploaded file against type and size rules. */
function validateFile(file: File | null): true | string {
  if (!file) return "Please upload a PDF.";
  const isPdf =
    file.type === "application/pdf" ||
    file.name.toLowerCase().endsWith(".pdf");
  if (!isPdf) return "Only PDF files are supported.";
  if (file.size > MAX_FILE_BYTES) return "File must be 25 MB or smaller.";
  return true;
}

/**
 * Form capturing the PDF and search parameters. Handles client-side
 * validation and hands a clean request up to the parent on submit.
 */
export function RecoveryForm({ onSubmit, isLoading }: RecoveryFormProps) {
  const {
    control,
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RecoveryFormValues>({
    defaultValues: {
      file: null,
      prefix: "",
      startYear: "",
      endYear: "",
    },
  });

  const submit = handleSubmit((values) => {
    onSubmit(values.file as File, {
      prefix: values.prefix.trim(),
      startYear: Number(values.startYear),
      endYear: Number(values.endYear),
    });
  });

  return (
    <form onSubmit={submit} noValidate className="space-y-5">
      <div className="space-y-1.5">
        <Label>Upload PDF</Label>
        <Controller
          control={control}
          name="file"
          rules={{ validate: validateFile }}
          render={({ field }) => (
            <FileUploader
              value={field.value}
              onChange={field.onChange}
              disabled={isLoading}
              error={errors.file?.message}
            />
          )}
        />
      </div>

      <div className="space-y-1.5">
        <Label htmlFor="prefix">Prefix</Label>
        <Input
          id="prefix"
          inputMode="numeric"
          placeholder="e.g. 89990"
          disabled={isLoading}
          aria-invalid={Boolean(errors.prefix)}
          {...register("prefix", {
            required: "Prefix is required.",
            pattern: {
              value: /^\d+$/,
              message: "Prefix must contain digits only.",
            },
          })}
        />
        {errors.prefix ? (
          <p className="text-sm text-destructive">{errors.prefix.message}</p>
        ) : null}
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div className="space-y-1.5">
          <Label htmlFor="startYear">Start Year</Label>
          <Input
            id="startYear"
            inputMode="numeric"
            placeholder="e.g. 1980"
            disabled={isLoading}
            aria-invalid={Boolean(errors.startYear)}
            {...register("startYear", {
              required: "Start year is required.",
              pattern: {
                value: YEAR_PATTERN,
                message: "Enter a 4-digit year.",
              },
            })}
          />
          {errors.startYear ? (
            <p className="text-sm text-destructive">
              {errors.startYear.message}
            </p>
          ) : null}
        </div>

        <div className="space-y-1.5">
          <Label htmlFor="endYear">End Year</Label>
          <Input
            id="endYear"
            inputMode="numeric"
            placeholder="e.g. 2005"
            disabled={isLoading}
            aria-invalid={Boolean(errors.endYear)}
            {...register("endYear", {
              required: "End year is required.",
              pattern: {
                value: YEAR_PATTERN,
                message: "Enter a 4-digit year.",
              },
              validate: (value, formValues) =>
                Number(value) >= Number(formValues.startYear) ||
                "End year must be on or after the start year.",
            })}
          />
          {errors.endYear ? (
            <p className="text-sm text-destructive">
              {errors.endYear.message}
            </p>
          ) : null}
        </div>
      </div>

      <Button type="submit" size="lg" className="w-full" disabled={isLoading}>
        {isLoading ? (
          <>
            <Loader2 className="size-4 animate-spin" aria-hidden />
            Recovering...
          </>
        ) : (
          <>
            <KeyRound className="size-4" aria-hidden />
            Recover Password
          </>
        )}
      </Button>
    </form>
  );
}
