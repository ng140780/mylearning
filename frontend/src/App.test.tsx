import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal(
  "fetch",
  vi.fn(async () => ({
    ok: true,
    json: async () => ({ status: "ok", service: "mylearning-backend" }),
  })),
);

function renderRoute(route: string) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <App />
    </MemoryRouter>,
  );
}

describe("Phase 2 application shell", () => {
  it.each([
    ["/dashboard", "Dashboard"],
    ["/courses", "Course catalogue"],
    ["/courses/web-development", "Course catalogue"],
    ["/learning", "My learning"],
    ["/lessons/css-box-model", "Lesson player"],
    ["/pathways", "Learning pathways"],
    ["/pathways/frontend-developer", "Learning pathways"],
    ["/programmes", "Academic programmes"],
    ["/programmes/bsc-computer-science", "Academic programmes"],
    ["/programmes/bsc-computer-science/editor", "Academic programmes"],
    ["/quizzes/css-layout", "Quiz interface"],
    ["/assignments/personal-portfolio", "Assignment & project"],
    ["/resources", "Resource library"],
    ["/analytics", "Progress & analytics"],
    ["/settings", "General settings"],
  ])("renders the %s route", (route, heading) => {
    renderRoute(route);
    expect(
      screen.getByRole("heading", { name: heading, level: 1 }),
    ).toBeInTheDocument();
  });

  it("renders and closes notification modal", async () => {
    const user = userEvent.setup();
    renderRoute("/dashboard");

    await user.click(
      screen.getByRole("button", { name: "3 unread notifications" }),
    );
    expect(
      screen.getByRole("dialog", { name: "Notifications" }),
    ).toBeInTheDocument();

    await user.click(
      screen.getByRole("button", { name: "Close Notifications" }),
    );
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("opens and closes the example modal", async () => {
    const user = userEvent.setup();
    renderRoute("/dashboard");

    await user.click(
      screen.getByRole("button", { name: "Open example action" }),
    );
    expect(
      screen.getByRole("dialog", { name: "Example action" }),
    ).toBeInTheDocument();

    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("expands and collapses sidebar", async () => {
    const user = userEvent.setup();
    renderRoute("/dashboard");

    await user.click(screen.getByRole("button", { name: "Collapse sidebar" }));
    expect(
      screen.getByRole("button", { name: "Expand sidebar" }),
    ).toBeInTheDocument();
  });

  it("switches tabs and toggles accordions", async () => {
    const user = userEvent.setup();
    renderRoute("/dashboard");

    await user.click(screen.getByRole("tab", { name: "Details" }));
    expect(
      screen.getByText("Detail content is ready for later domain data."),
    ).toBeInTheDocument();

    const additionalSection = screen.getByRole("button", {
      name: "Additional section",
    });
    expect(additionalSection).toHaveAttribute("aria-expanded", "false");
    await user.click(additionalSection);
    expect(additionalSection).toHaveAttribute("aria-expanded", "true");
  });

  it("renders the unknown-route page", () => {
    renderRoute("/unknown");
    expect(
      screen.getByRole("heading", { name: "Page not found" }),
    ).toBeInTheDocument();
  });
});
