import { useId, useState, type ReactNode } from "react";

export interface TabItem {
  label: string;
  content: ReactNode;
}

export function Tabs({ items }: { items: TabItem[] }) {
  const [activeIndex, setActiveIndex] = useState(0);
  const id = useId();

  return (
    <div>
      <div
        role="tablist"
        aria-label="Content tabs"
        className="flex gap-1 border-b border-outline-variant"
      >
        {items.map((item, index) => (
          <button
            key={item.label}
            id={`${id}-tab-${index}`}
            type="button"
            role="tab"
            aria-selected={activeIndex === index}
            aria-controls={`${id}-panel-${index}`}
            onClick={() => setActiveIndex(index)}
            className={`border-b-2 px-4 py-2 text-label-lg ${
              activeIndex === index
                ? "border-primary text-primary"
                : "border-transparent text-on-surface-variant"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div
        role="tabpanel"
        id={`${id}-panel-${activeIndex}`}
        aria-labelledby={`${id}-tab-${activeIndex}`}
        className="pt-4"
      >
        {items[activeIndex]?.content}
      </div>
    </div>
  );
}
