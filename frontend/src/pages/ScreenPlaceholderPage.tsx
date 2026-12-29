import { useState } from "react";
import { useLocation, useParams } from "react-router-dom";
import { Accordion } from "../components/Accordion";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { Tabs } from "../components/Tabs";
import { Modal } from "../components/Modal";
import courseImage from "../assets/shared/course-web.png";

const pageLabels: Record<string, string> = {
  dashboard: "Dashboard",
  courses: "Course catalogue",
  learning: "My learning",
  lessons: "Lesson player",
  pathways: "Learning pathways",
  programmes: "Academic programmes",
  quizzes: "Quiz interface",
  assignments: "Assignment & project",
  resources: "Resource library",
  analytics: "Progress & analytics",
  settings: "General settings",
};

export function ScreenPlaceholderPage() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const location = useLocation();
  const params = useParams();
  const segment =
    location.pathname.split("/").filter(Boolean)[0] ?? "dashboard";
  const title = pageLabels[segment] ?? "MyLearning";
  const identifier = Object.values(params)[0];

  return (
    <div className="flex flex-col gap-6">
      <Card className="p-6">
        <div className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
          <div>
            <Badge tone="primary">Phase 2 foundation</Badge>
            <h1 className="mt-2 font-headline text-headline-lg font-bold text-on-surface">
              {title}
            </h1>
            <p className="mt-1 max-w-prose text-body-md text-on-surface-variant">
              This route uses the approved Stitch application shell. Domain
              content and business behaviour will be added in later phases.
            </p>
            {identifier && (
              <p className="mt-2 font-mono text-mono-sm text-outline">
                Route identifier: {identifier}
              </p>
            )}
          </div>
          {segment === "dashboard" && (
            <Button onClick={() => setIsModalOpen(true)}>
              Open example action
            </Button>
          )}
        </div>
      </Card>

      <Modal
        open={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        title="Example action"
      >
        <p className="text-body-md text-on-surface-variant">
          This modal demonstrates the shared open, close, and keyboard-dismiss
          behaviour. It contains no business action.
        </p>
      </Modal>

      <div className="grid gap-4 md:grid-cols-3">
        {[1, 2, 3].map((item) => (
          <Card key={item} interactive className="overflow-hidden">
            <div className="h-28 overflow-hidden bg-surface-container">
              {segment === "dashboard" || segment === "courses" ? (
                <img
                  src={courseImage}
                  alt=""
                  className="h-full w-full object-cover"
                />
              ) : (
                <div className="flex h-full items-center justify-center">
                  <span
                    className="material-symbols-outlined text-[32px] text-outline"
                    aria-hidden="true"
                  >
                    {segment === "learning" || segment === "lessons"
                      ? "play_lesson"
                      : segment === "analytics"
                        ? "insights"
                        : "school"}
                  </span>
                </div>
              )}
            </div>
            <div className="p-4">
              <h2 className="font-headline text-headline-sm">
                Example {title} item {item}
              </h2>
              <p className="mt-1 text-body-sm text-on-surface-variant">
                Temporary presentation placeholder.
              </p>
            </div>
          </Card>
        ))}
      </div>

      <Card className="p-4">
        <Tabs
          items={[
            {
              label: "Overview",
              content: (
                <p className="text-body-md text-on-surface-variant">
                  Overview content uses the reusable Stitch tabs pattern.
                </p>
              ),
            },
            {
              label: "Details",
              content: (
                <p className="text-body-md text-on-surface-variant">
                  Detail content is ready for later domain data.
                </p>
              ),
            },
          ]}
        />
      </Card>

      <Card className="p-4">
        <Accordion
          items={[
            {
              title: "Example section",
              defaultOpen: true,
              content:
                "This accordion demonstrates the shared interaction pattern.",
            },
            {
              title: "Additional section",
              content:
                "Domain-specific curriculum content is intentionally excluded.",
            },
          ]}
        />
      </Card>
    </div>
  );
}
