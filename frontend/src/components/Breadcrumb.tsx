import { Link } from "react-router-dom";

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

export function Breadcrumb({ items }: { items: BreadcrumbItem[] }) {
  return (
    <nav
      aria-label="Breadcrumb"
      className="flex min-w-0 items-center gap-1.5 truncate text-body-sm text-on-surface-variant"
    >
      {items.map((item, index) => (
        <span
          key={`${item.label}-${index}`}
          className="flex min-w-0 items-center gap-1.5"
        >
          {index > 0 && (
            <span
              className="material-symbols-outlined text-[16px] text-outline"
              aria-hidden="true"
            >
              chevron_right
            </span>
          )}
          {item.href ? (
            <Link
              to={item.href}
              className="truncate text-label-md text-on-surface-variant hover:text-on-surface"
            >
              {item.label}
            </Link>
          ) : (
            <span
              aria-current="page"
              className="truncate text-label-md font-medium text-on-surface"
            >
              {item.label}
            </span>
          )}
        </span>
      ))}
    </nav>
  );
}
