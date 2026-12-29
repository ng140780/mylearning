import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal(
  "fetch",
  vi.fn(async (input: RequestInfo | URL) => {
    const url = String(input);
    if (url.includes("/api/courses/lessons/2")) {
      return {
        ok: true,
        json: async () => ({
          id: 2,
          title: "Video Lesson",
          slug: "video-lesson",
          description: "Video lesson description",
          lesson_type: "video",
          content: [{ type: "heading", level: 2, text: "Video lesson" }],
          video_url: "",
          duration: 20,
          display_order: 2,
          publication_status: "published",
          topic_title: "Test topic",
          section_title: "Test section",
          course_slug: "introduction-to-web-development",
          course_title: "Introduction to Web Development",
          previous_lesson_id: 1,
          next_lesson_id: null,
          resources: [],
        }),
      };
    }
    if (url.includes("/api/courses/lessons/")) {
      return {
        ok: true,
        json: async () => ({
          id: 1,
          title: "Test Lesson",
          slug: "test-lesson",
          description: "Test lesson description",
          lesson_type: "text",
          content: [{ type: "paragraph", text: "Lesson content" }],
          video_url: "",
          duration: 20,
          display_order: 1,
          publication_status: "published",
          topic_title: "Test topic",
          section_title: "Test section",
          course_slug: "introduction-to-web-development",
          course_title: "Introduction to Web Development",
          previous_lesson_id: null,
          next_lesson_id: null,
          resources: [],
        }),
      };
    }
    if (url.includes("/api/courses/introduction-to-web-development")) {
      return {
        ok: true,
        json: async () => ({
          id: 1,
          title: "Introduction to Web Development",
          slug: "introduction-to-web-development",
          description: "Test course",
          short_description: "Test course",
          thumbnail: null,
          thumbnail_url: null,
          difficulty: "beginner",
          learning_objectives: ["Understand the web"],
          estimated_duration: 540,
          publication_status: "published",
          created_at: "2026-01-01T00:00:00Z",
          updated_at: "2026-01-01T00:00:00Z",
          sections: [],
          resources: [],
        }),
      };
    }
    if (url.includes("/api/pathways/frontend-developer")) {
      return {
        ok: true,
        json: async () => ({
          id: 1,
          title: "Frontend Developer",
          slug: "frontend-developer",
          description: "A frontend learning journey.",
          short_description: "Learn frontend development.",
          thumbnail: null,
          thumbnail_url: null,
          learning_objectives: [],
          difficulty: "beginner",
          estimated_duration: 0,
          publication_status: "published",
          course_count: 0,
          stages: [],
          course_links: [],
        }),
      };
    }
    if (url.includes("/api/pathways/")) {
      return {
        ok: true,
        json: async () => ({
          count: 0,
          next: null,
          previous: null,
          results: [],
        }),
      };
    }
    if (url.includes("/api/programmes/bsc-computer-science")) {
      return {
        ok: true,
        json: async () => ({
          id: 1,
          title: "Bachelor of Computer Science",
          slug: "bsc-computer-science",
          description: "A flexible sample programme.",
          qualification_type: "Bachelor",
          learning_objectives: [],
          duration: 36,
          publication_status: "published",
          node_count: 0,
          course_count: 0,
          structure: [],
        }),
      };
    }
    if (url.includes("/api/programmes/")) {
      return {
        ok: true,
        json: async () => ({
          count: 0,
          next: null,
          previous: null,
          results: [],
        }),
      };
    }
    if (url.includes("/api/courses/")) {
      return {
        ok: true,
        json: async () => ({
          count: 0,
          next: null,
          previous: null,
          results: [],
        }),
      };
    }
    return {
      ok: true,
      json: async () => ({ status: "ok", service: "mylearning-backend" }),
    };
  }),
);

function renderRoute(route: string) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <App />
    </MemoryRouter>,
  );
}

describe("MyLearning application routes and shell", () => {
  it.each([
    ["/dashboard", "Dashboard"],
    ["/courses", "Course catalogue"],
    [
      "/courses/introduction-to-web-development",
      "Introduction to Web Development",
    ],
    ["/learning", "My learning"],
    ["/lessons/1", "Test Lesson"],
    ["/pathways", "Learning pathways"],
    ["/pathways/frontend-developer", "Frontend Developer"],
    ["/programmes", "Academic programmes"],
    ["/programmes/bsc-computer-science", "Bachelor of Computer Science"],
    ["/programmes/bsc-computer-science/editor", "Structure editor"],
    ["/quizzes/css-layout", "Quiz interface"],
    ["/assignments/personal-portfolio", "Assignment & project"],
    ["/resources", "Resource library"],
    ["/analytics", "Progress & analytics"],
    ["/settings", "General settings"],
  ])("renders the %s route", async (route, heading) => {
    renderRoute(route);
    expect(
      await screen.findByRole("heading", { name: heading, level: 1 }),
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

  it("filters the course catalogue with search and difficulty controls", async () => {
    const user = userEvent.setup();
    renderRoute("/courses");

    const search = screen.getByRole("searchbox", { name: "Search courses" });
    await user.type(search, "web");
    expect(search).toHaveValue("web");

    await user.selectOptions(
      screen.getByRole("combobox", { name: "Filter by difficulty" }),
      "beginner",
    );
    expect(
      screen.getByRole("combobox", { name: "Filter by difficulty" }),
    ).toHaveValue("beginner");
  });

  it("renders placeholder video state for a lesson without media", async () => {
    renderRoute("/lessons/2");
    expect(
      await screen.findByText(
        "Placeholder video media — no video URL configured.",
      ),
    ).toBeInTheDocument();
  });

  it("renders the unknown-route page", () => {
    renderRoute("/unknown");
    expect(
      screen.getByRole("heading", { name: "Page not found" }),
    ).toBeInTheDocument();
  });
});
