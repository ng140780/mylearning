import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal(
  "fetch",
  vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    if (url.includes("/api/activities/quizzes/css-layout/start_attempt/")) {
      return {
        ok: true,
        status: 201,
        json: async () => ({
          id: 99,
          attempt_number: 1,
          status: "in_progress",
          question_order: [7],
          answer_option_orders: {},
          score: null,
          maximum_marks: "1",
          passed: null,
          started_at: new Date().toISOString(),
          submitted_at: null,
          time_spent_seconds: 0,
          answers: [],
          questions: [
            {
              id: 7,
              prompt: "Which CSS property enables flex layout?",
              question_type: "multiple_choice",
              answer_options: [
                { id: "flex", text: "display: flex" },
                { id: "block", text: "display: block" },
              ],
              marks: "1",
              display_order: 0,
            },
          ],
        }),
      };
    }
    if (url.includes("/api/activities/quiz-attempts/99/submit/")) {
      return {
        ok: true,
        json: async () => ({
          id: 99,
          attempt_number: 1,
          status: "submitted",
          question_order: [7],
          answer_option_orders: {},
          score: "1",
          maximum_marks: "1",
          passed: true,
          started_at: new Date().toISOString(),
          submitted_at: new Date().toISOString(),
          time_spent_seconds: 12,
          answers: [
            {
              question_id: 7,
              response: ["flex"],
              is_correct: true,
              marks_awarded: "1",
              explanation: "Flex layout is enabled with display: flex.",
            },
          ],
          questions: [
            {
              id: 7,
              prompt: "Which CSS property enables flex layout?",
              question_type: "multiple_choice",
              answer_options: [
                { id: "flex", text: "display: flex" },
                { id: "block", text: "display: block" },
              ],
              marks: "1",
              display_order: 0,
            },
          ],
        }),
      };
    }
    if (url.includes("/api/progress/summary/")) {
      return {
        ok: true,
        json: async () => ({
          counts: {
            tracked: 0,
            completed: 0,
            in_progress: 0,
            time_spent_seconds: 0,
          },
          by_type: {
            course: [],
            learningpathway: [],
            academicprogramme: [],
            learningactivity: [],
            programmenode: [],
          },
          recent: [],
        }),
      };
    }
    if (url.includes("/api/activities/quizzes/css-layout/attempts/")) {
      return { ok: true, json: async () => [] };
    }
    if (url.includes("/api/activities/quizzes/css-layout/")) {
      return {
        ok: true,
        json: async () => ({
          id: 1,
          title: "CSS Quiz",
          slug: "css-layout",
          description: "Test quiz",
          instructions: "Answer these questions.",
          activity_type: "quiz",
          publication_status: "published",
          available_from: null,
          available_until: null,
          due_at: null,
          maximum_attempts: 0,
          completion_requirements: {},
          quiz: {
            pass_mark: "1",
            randomize_question_order: false,
            randomize_answer_options: false,
            maximum_marks: "1",
            questions: [],
          },
        }),
      };
    }
    if (
      url.includes(
        "/api/activities/assignments/personal-portfolio/submissions/",
      )
    ) {
      if (init?.method === "POST") {
        return {
          ok: true,
          status: 201,
          json: async () => ({
            id: 11,
            attempt_number: 1,
            submission_text: "My portfolio source",
            repository_url: "",
            status: "submitted",
            submitted_at: new Date().toISOString(),
            feedback: "",
            score: null,
            graded_at: null,
            time_spent_seconds: 0,
            created_at: new Date().toISOString(),
            files: [],
          }),
        };
      }
      return { ok: true, json: async () => [] };
    }
    if (url.includes("/api/activities/assignments/personal-portfolio/")) {
      return {
        ok: true,
        json: async () => ({
          id: 2,
          title: "Portfolio project",
          slug: "personal-portfolio",
          description: "Build a personal portfolio.",
          instructions: "Submit your work.",
          activity_type: "project",
          publication_status: "published",
          available_from: null,
          available_until: null,
          due_at: null,
          completion_requirements: {},
          requirements: [],
          maximum_attempts: 0,
          allow_late_submission: false,
          maximum_marks: "10",
          placements: [],
        }),
      };
    }
    if (url.includes("/api/activities/assessments/4/")) {
      return {
        ok: true,
        json: async () => ({
          id: 4,
          activity: 3,
          title: "Frontend Foundations Assessment",
          description: "Combined quiz and project results.",
          maximum_marks: "100.00",
          pass_mark: "60.00",
          components: [
            {
              id: 2,
              activity: 7,
              activity_title: "CSS Quiz",
              activity_type: "quiz",
              weight_percent: "60.00",
              maximum_marks: "10.00",
              display_order: 0,
              required: true,
            },
          ],
          learner_result: {
            weighted_percent: 60,
            available_weight_percent: 60,
            components: [
              {
                activity_id: 7,
                title: "CSS Quiz",
                weight_percent: "60.00",
                completion_percent: 100,
                score: "10.00",
                maximum_score: "10.00",
              },
            ],
          },
        }),
      };
    }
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
    ["/quizzes/css-layout", "CSS Quiz"],
    ["/assignments/personal-portfolio", "Portfolio project"],
    ["/assessments/4", "Frontend Foundations Assessment"],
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

  it("dismisses the notification modal with Escape", async () => {
    const user = userEvent.setup();
    renderRoute("/dashboard");

    await user.click(
      screen.getByRole("button", { name: "3 unread notifications" }),
    );
    expect(
      screen.getByRole("dialog", { name: "Notifications" }),
    ).toBeInTheDocument();

    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("expands and collapses sidebar", async () => {
    const user = userEvent.setup();
    renderRoute("/learning");

    await user.click(screen.getByRole("button", { name: "Collapse sidebar" }));
    expect(
      screen.getByRole("button", { name: "Expand sidebar" }),
    ).toBeInTheDocument();
  });

  it("switches tabs and toggles accordions", async () => {
    const user = userEvent.setup();
    renderRoute("/learning");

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

  it("saves lesson completion through the progress API", async () => {
    const user = userEvent.setup();
    renderRoute("/lessons/1");

    await user.click(
      await screen.findByRole("button", { name: "Mark as complete" }),
    );
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Lesson completed. Your progress has been saved.",
    );
  });

  it("starts and submits an automatically graded quiz", async () => {
    const user = userEvent.setup();
    renderRoute("/quizzes/css-layout");

    await user.click(await screen.findByRole("button", { name: "Start quiz" }));
    expect(vi.mocked(fetch)).toHaveBeenCalledWith(
      expect.stringContaining(
        "/api/activities/quizzes/css-layout/start_attempt/",
      ),
      expect.objectContaining({ method: "POST" }),
    );
    expect(
      await screen.findByText(/Which CSS property enables flex layout/),
    ).toBeInTheDocument();
    await user.click(screen.getByLabelText("display: flex"));
    await user.click(screen.getByRole("button", { name: "Submit quiz" }));
    expect(await screen.findByText("Score: 1 / 1 pts")).toBeInTheDocument();
  });

  it("sends an assignment submission and confirms success", async () => {
    const user = userEvent.setup();
    renderRoute("/assignments/personal-portfolio");

    await user.type(
      await screen.findByLabelText("Submission text"),
      "My portfolio source",
    );
    await user.click(screen.getByRole("button", { name: "Submit activity" }));
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Submission received.",
    );
  });

  it("renders weighted assessment results", async () => {
    renderRoute("/assessments/4");

    expect(
      await screen.findByText("Score: 60.00 / 100.00"),
    ).toBeInTheDocument();
    expect(screen.getByText("Passed")).toBeInTheDocument();
    expect(screen.getByText("CSS Quiz")).toBeInTheDocument();
    expect(screen.getByText(/60.00% weight/)).toBeInTheDocument();
  });

  it("renders the unknown-route page", () => {
    renderRoute("/unknown");
    expect(
      screen.getByRole("heading", { name: "Page not found" }),
    ).toBeInTheDocument();
  });
});
