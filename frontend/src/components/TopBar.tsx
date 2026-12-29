import { useLocation } from "react-router-dom";
import { Breadcrumb, type BreadcrumbItem } from "./Breadcrumb";
import { IconButton } from "./IconButton";
import { NotificationButton } from "./NotificationButton";
import { SearchBar } from "./SearchBar";
import { UserProfile } from "./UserProfile";

interface TopBarProps {
  isCollapsed: boolean;
  onOpenMobile: () => void;
}

function getBreadcrumbItems(pathname: string): BreadcrumbItem[] {
  const base: BreadcrumbItem[] = [{ label: "MyLearning", href: "/dashboard" }];
  const pageNames: Record<string, string> = {
    dashboard: "Dashboard",
    courses: "Courses",
    learning: "My Learning",
    lessons: "Lesson",
    pathways: "Learning Pathways",
    programmes: "Academic Programmes",
    quizzes: "Quiz",
    assignments: "Assignment",
    resources: "Resource Library",
    analytics: "Progress & Analytics",
    settings: "Settings",
  };
  const segment = pathname.split("/").filter(Boolean)[0];
  if (segment) base.push({ label: pageNames[segment] ?? segment });
  return base;
}

export function TopBar({ isCollapsed, onOpenMobile }: TopBarProps) {
  const location = useLocation();
  void isCollapsed;

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-outline-variant bg-surface px-4 lg:px-6">
      <div className="flex min-w-0 items-center gap-3">
        <IconButton
          label="Open navigation"
          className="lg:hidden"
          onClick={onOpenMobile}
        >
          <span
            className="material-symbols-outlined text-[22px]"
            aria-hidden="true"
          >
            menu
          </span>
        </IconButton>
        <Breadcrumb items={getBreadcrumbItems(location.pathname)} />
      </div>
      <div className="flex items-center gap-3">
        <SearchBar />
        <NotificationButton />
        <UserProfile />
      </div>
    </header>
  );
}
