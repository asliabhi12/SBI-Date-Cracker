import { ShieldCheck } from "lucide-react";

/** Page title and subtitle shown at the top of the recovery view. */
export function Header() {
  return (
    <header className="flex flex-col items-center gap-3 text-center">
      <div className="flex size-12 items-center justify-center rounded-2xl bg-primary/5 ring-1 ring-foreground/10">
        <ShieldCheck className="size-6 text-primary" aria-hidden />
      </div>
      <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">
        Secure Document Recovery
      </h1>
      <p className="max-w-md text-pretty text-sm text-muted-foreground sm:text-base">
        Recover access to your own password-protected PDF using known password
        patterns.
      </p>
    </header>
  );
}
