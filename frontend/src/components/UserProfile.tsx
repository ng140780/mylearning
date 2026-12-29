import { Link } from "react-router-dom";
import avatarUrl from "../assets/shared/user-avatar.png";
import { useCurrentSession } from "../hooks/useCurrentSession";

export function UserProfile() {
  const { session, isLoading, error } = useCurrentSession();
  const label = isLoading
    ? "Loading account"
    : error
      ? "Account unavailable"
      : session?.authenticated
        ? session.first_name || session.username
        : "Sign in";

  return (
    <Link
      to={session?.authenticated ? "/settings" : "/login"}
      className="flex items-center gap-2.5 border-l border-outline-variant pl-2"
      aria-label={session?.authenticated ? "Open account settings" : "Sign in"}
    >
      <img
        src={avatarUrl}
        alt=""
        className="size-8 rounded-full border border-outline-variant object-cover"
      />
      <span className="hidden text-left sm:flex sm:flex-col">
        <span className="text-label-md font-medium leading-tight">{label}</span>
        <span className="text-body-sm text-on-surface-variant leading-tight">
          {session?.authenticated
            ? session.is_staff
              ? "Staff account"
              : "Learner account"
            : "MyLearning account"}
        </span>
      </span>
    </Link>
  );
}
