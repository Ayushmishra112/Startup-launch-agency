import { LiveDashboard } from "@/components/engagement/live-dashboard";

export default async function EngagementPage({
  params,
}: {
  params: Promise<{ engagementId: string }>;
}) {
  const { engagementId } = await params;
  return <LiveDashboard engagementId={engagementId} />;
}
