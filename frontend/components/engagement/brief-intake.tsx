"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

import { CouncilStage } from "@/components/council/council-stage";
import { Speech } from "@/components/council/speech";
import { AppHeader } from "@/components/engagement/app-header";
import { seatFor } from "@/features/engagement/council";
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

  const welcome = (
    <Speech
      name={seatFor("ceo").name}
      seat={seatFor("ceo")}
      text="Put your idea on the table. Each of us will look at it, and we will argue it out in front of you."
      verb="welcomes you"
    />
  );

  return (
    <>
      <AppHeader state="The council is seated" />
      <main className="council">
        <CouncilStage>{welcome}</CouncilStage>
        <div className="speechcard">{welcome}</div>
        <footer className="dock">
          <form onSubmit={handleSubmit}>
            <label className="sr-only" htmlFor="startup-idea">Startup idea</label>
            <textarea
              id="startup-idea"
              minLength={10}
              onChange={(event) => setIdea(event.target.value)}
              placeholder="What do you want to build? Who is it for, and what problem does it solve?"
              required
              value={idea}
            />
            <button className="linklike" onClick={() => setIdea(EXAMPLE)} type="button">Use an example brief</button>
            <button className="solid" disabled={submitting || idea.trim().length < 10} type="submit">
              {submitting ? "Calling the council…" : "Put it to the council"}
            </button>
          </form>
          <p className="note">{idea.trim().length} characters. Nothing is published or charged.</p>
          {error ? <p className="error-text" role="alert">{error}</p> : null}
        </footer>
      </main>
    </>
  );
}
