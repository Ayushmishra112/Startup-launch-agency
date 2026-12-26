import Link from "next/link";
import type { ReactNode } from "react";

export function AppHeader({ state, children }: { state?: string; children?: ReactNode }) {
  return (
    <header className="masthead">
      <div className="wrap">
        <Link aria-label="Launch Office home" className="brand" href="/">
          Launch Office
        </Link>
        {state ? <span className="state">{state}</span> : null}
        {children}
      </div>
    </header>
  );
}
