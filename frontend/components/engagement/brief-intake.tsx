"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

import { createEngagement } from "@/features/engagement/api";

const EXAMPLE = "I want to build an AI tutor that helps engineering students master difficult concepts through adaptive, worked examples.";

export function BriefIntake() {
  const router = useRouter();
  const [idea, setIdea] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (idea.trim().length < 10) return;
    setSubmitting(true);
    setError(null);
    try {
      const engagement = await createEngagement(idea.trim());
      router.push(`/engagements/${engagement.id}`);
    } catch {
      setError("The agency could not open this engagement. Confirm the API is running and try again.");
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-dvh bg-canvas">
      <header className="flex h-[68px] items-center border-b border-edge-soft px-5 sm:px-8">
        <div className="grid size-8 place-items-center rounded-md bg-accent font-mono text-[10px] font-semibold text-canvas">LO</div>
        <div className="ml-3">
          <p className="text-[12px] font-medium text-ink">Launch Office</p>
          <p className="font-mono text-[9px] uppercase tracking-[0.13em] text-faint">Autonomous consulting firm</p>
        </div>
        <span className="ml-auto rounded-full border border-edge px-2.5 py-1 text-[10px] text-muted">8 specialists available</span>
      </header>

      <div className="mx-auto grid min-h-[calc(100dvh-68px)] max-w-6xl items-center gap-10 px-5 py-10 lg:grid-cols-[0.72fr_1.28fr] lg:px-8">
        <section>
          <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-accent">Your agency is ready</p>
          <h1 className="mt-4 max-w-md text-balance text-[38px] font-medium leading-[1.02] tracking-[-0.04em] text-ink sm:text-[48px]">
            Open a startup engagement.
          </h1>
          <p className="mt-5 max-w-md text-[15px] leading-7 text-muted">
            Submit one clear idea. The CEO assigns seven specialists, their findings appear live, and an independent reviewer checks the final recommendation.
          </p>
          <p className="mt-8 text-[11px] font-medium text-ink">What happens next</p>
          <ol className="mt-3 space-y-3 border-t border-edge-soft pt-4">
            {[
              ["01", "The CEO scopes and assigns the brief"],
              ["02", "You enter the live agency room immediately"],
              ["03", "Seven report sections update as work completes"],
            ].map(([number, label]) => (
              <li className="flex items-center gap-3 text-[12px] leading-5 text-muted" key={number}>
                <span className="font-mono text-[11px] text-muted">{number}</span>
                {label}
              </li>
            ))}
          </ol>
        </section>

        <section className="rounded-xl border border-edge bg-panel p-4 shadow-[0_24px_80px_rgba(0,0,0,0.28)] sm:p-6">
          <div className="flex items-center justify-between border-b border-edge-soft pb-4">
            <div>
              <p className="font-mono text-[10px] uppercase tracking-[0.13em] text-muted">Engagement brief</p>
              <h2 className="mt-1 text-sm font-medium text-ink">What are you building?</h2>
            </div>
            <span className="flex items-center gap-2 text-[10px] text-success"><span className="size-1.5 animate-signal rounded-full bg-success" />Agency available</span>
          </div>

          <form className="mt-5" onSubmit={handleSubmit}>
            <label className="sr-only" htmlFor="startup-idea">Startup idea</label>
            <textarea
              className="min-h-48 w-full resize-none rounded-lg border border-edge bg-black/15 p-4 text-[15px] leading-7 text-ink outline-none transition-colors placeholder:text-faint focus:border-accent/45 focus:ring-2 focus:ring-accent/10"
              id="startup-idea"
              minLength={10}
              onChange={(event) => setIdea(event.target.value)}
              placeholder="Describe the problem, who experiences it, and the product you imagine…"
              required
              value={idea}
            />
            <div className="mt-2 flex items-center justify-between gap-3 text-[11px] leading-4 text-muted">
              <span>Describe the problem, customer, and proposed product.</span>
              <span className="shrink-0 font-mono tabular-nums">{idea.trim().length} characters</span>
            </div>
            <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
              <button
                className="min-h-11 text-left text-[11px] text-muted underline decoration-edge underline-offset-4 transition-colors hover:text-ink"
                onClick={() => setIdea(EXAMPLE)}
                type="button"
              >
                Use an example brief
              </button>
              <button
                className="min-h-11 rounded-md bg-accent px-5 text-[11px] font-semibold text-canvas transition-colors hover:bg-[#e2ff91] disabled:cursor-not-allowed disabled:opacity-45"
                disabled={submitting || idea.trim().length < 10}
                type="submit"
              >
                {submitting ? "Opening engagement…" : "Start the engagement"}
              </button>
            </div>
            <p className="mt-3 text-right text-[11px] leading-4 text-muted">Creates a live workspace. No payment or external publishing.</p>
            {error ? <p className="mt-4 rounded-md border border-danger/20 bg-danger/[0.06] p-3 text-[11px] text-danger" role="alert">{error}</p> : null}
          </form>
        </section>
      </div>
    </main>
  );
}
