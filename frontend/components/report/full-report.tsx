import type { ReportSection } from "@/types/engagement";

export function FullReport({ sections }: { sections: ReportSection[] }) {
  return (
    <div className="report">
      {sections.map((section) => (
        <section id={`r-${section.id}`} key={section.id}>
          <h2>{section.title}</h2>
          <p className="by">
            {[
              `Section ${Number(section.number)}`,
              section.owner,
              section.status === "ready" ? null : section.status,
              section.confidence === undefined ? null : `${section.confidence}% confidence`,
              section.updatedAt,
            ]
              .filter(Boolean)
              .join(", ")}
          </p>
          <p className="lede">{section.summary}</p>
          <ul className="bullets">
            {section.highlights.map((highlight, index) => (
              <li key={index}>{highlight}</li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
