import { Link } from "react-router-dom";
import avatarUrl from "../assets/shared/user-avatar.png";

export function UserProfile() {
  return (
    <Link
      to="/settings"
      className="flex items-center gap-2.5 border-l border-outline-variant pl-2"
      aria-label="Open Maya Lin profile settings"
    >
      <img
        src={avatarUrl}
        alt=""
        className="size-8 rounded-full border border-outline-variant object-cover"
      />
      <span className="hidden text-left sm:flex sm:flex-col">
        <span className="text-label-md font-medium leading-tight">
          Maya Lin
        </span>
        <span className="text-body-sm text-on-surface-variant leading-tight">
          BSc CS · Yr 1
        </span>
      </span>
    </Link>
  );
}
