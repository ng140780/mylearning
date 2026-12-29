import { useState } from "react";
import { IconButton } from "./IconButton";
import { Modal } from "./Modal";

export function NotificationButton() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <div className="relative">
        <IconButton
          label="3 unread notifications"
          onClick={() => setIsOpen(true)}
        >
          <span
            className="material-symbols-outlined text-[20px]"
            aria-hidden="true"
          >
            notifications
          </span>
        </IconButton>
        <span className="absolute right-1.5 top-1.5 size-2 rounded-full bg-primary-container" />
      </div>
      <Modal
        open={isOpen}
        onClose={() => setIsOpen(false)}
        title="Notifications"
      >
        <div className="flex flex-col gap-3">
          <p className="text-body-md text-on-surface-variant">
            You have 3 unread notifications.
          </p>
          <ul className="flex flex-col gap-2 text-body-sm">
            <li className="rounded border border-outline-variant p-3">
              Your next lesson is ready.
            </li>
            <li className="rounded border border-outline-variant p-3">
              Your weekly learning summary is available.
            </li>
            <li className="rounded border border-outline-variant p-3">
              An assignment deadline is approaching.
            </li>
          </ul>
        </div>
      </Modal>
    </>
  );
}
