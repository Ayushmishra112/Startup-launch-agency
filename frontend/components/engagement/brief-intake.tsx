"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

import { AppHeader } from "@/components/engagement/app-header";
import { RouteMap } from "@/components/route/route-map";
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
    <>
      <AppHeader />
      <main className="wrap start">
        <h1>What do you want to build?</h1>
        <form onSubmit={handleSubmit}>
          <label className="sr-only" htmlFor="startup-idea">Startup idea</label>
          <textarea
            id="startup-idea"
            minLength={10}
            onChange={(event) => setIdea(event.target.value)}
            placeholder="The problem, who has it, and the product you have in mind"
            required
            value={idea}
          />
          <div className="actions">
            <span className="note">{idea.trim().length} characters. Nothing is published or charged.</span>
            <button className="textlink" onClick={() => setIdea(EXAMPLE)} type="button">
              Use an example brief
            </button>
            <button className="btn solid" disabled={submitting || idea.trim().length < 10} type="submit">
              {submitting ? "Opening engagement…" : "Start the engagement"}
            </button>
          </div>
          {error ? <p className="error-text" role="alert">{error}</p> : null}
        </form>
        <p className="promise">Your idea takes this route. The reviewer can send work back.</p>
        <RouteMap />
      </main>
    </>
  );
}
