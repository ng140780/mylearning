import { Link } from "react-router-dom";

export function NotificationButton() {
  return (
    <Link
      to="/analytics"
      aria-label="View learning activity and progress"
      className="flex size-10 items-center justify-center rounded-full text-on-surface-variant hover:bg-surface-container-low focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary"
    >
      <span
        className="material-symbols-outlined text-[20px]"
        aria-hidden="true"
      >
        notifications
      </span>
    </Link>
  );
}
