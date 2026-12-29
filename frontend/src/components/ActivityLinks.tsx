import { Link } from "react-router-dom";

import { Badge } from "./Badge";
import type { ActivityPlacementSummary } from "../types/activities";

function activityHref(placement: ActivityPlacementSummary) {
  const { activity } = placement;
  if (activity.activity_type === "quiz") return `/quizzes/${activity.slug}`;
  if (activity.activity_type === "assessment" && activity.assessment_id) {
    return `/assessments/${activity.assessment_id}`;
  }
  return `/assignments/${activity.slug}`;
}

export function ActivityLinks({
  activities,
}: {
  activities: ActivityPlacementSummary[];
}) {
  if (!activities.length) return null;

  return (
    <ul className="mt-2 flex flex-col gap-2" aria-label="Available activities">
      {activities.map((placement) => (
        <li key={placement.id}>
          <Link
            to={activityHref(placement)}
            className="flex flex-wrap items-center justify-between gap-2 rounded border border-outline-variant px-3 py-2 hover:bg-surface-container-low"
          >
            <span className="font-medium text-primary">
              {placement.activity.title}
            </span>
            <span className="flex items-center gap-2">
              <Badge tone="neutral">
                {placement.activity.activity_type.replace("_", " ")}
              </Badge>
              {placement.required && (
                <span className="text-label-sm text-on-surface-variant">
                  Required
                </span>
              )}
            </span>
          </Link>
        </li>
      ))}
    </ul>
  );
}
