import { useState, type ReactNode } from "react";

export interface AccordionItem {
  title: string;
  content: ReactNode;
  defaultOpen?: boolean;
}

export function Accordion({ items }: { items: AccordionItem[] }) {
  const [openIndexes, setOpenIndexes] = useState<Set<number>>(
    new Set(
      items
        .map((item, index) => (item.defaultOpen ? index : -1))
        .filter((index) => index >= 0),
    ),
  );

  function toggle(index: number) {
    setOpenIndexes((current) => {
      const next = new Set(current);
      if (next.has(index)) next.delete(index);
      else next.add(index);
      return next;
    });
  }

  return (
    <div className="flex flex-col gap-2">
      {items.map((item, index) => {
        const open = openIndexes.has(index);
        return (
          <div
            key={item.title}
            className="overflow-hidden rounded border border-outline-variant"
          >
            <button
              type="button"
              aria-expanded={open}
              onClick={() => toggle(index)}
              className="flex w-full items-center justify-between bg-surface-container-low px-4 py-3 text-left text-title-md font-semibold"
            >
              <span>{item.title}</span>
              <span
                className="material-symbols-outlined text-[18px]"
                aria-hidden="true"
              >
                {open ? "expand_less" : "expand_more"}
              </span>
            </button>
            {open && (
              <div className="border-t border-outline-variant p-4 text-body-md">
                {item.content}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
