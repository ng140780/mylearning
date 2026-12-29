import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Badge } from "../components/Badge";
import { Button } from "../components/Button";
import { Card } from "../components/Card";
import { ApiError } from "../services/apiClient";
import { ProgressBar } from "../components/ProgressBar";
import { EmptyState, LoadingState } from "../components/States";
import {
  getQuiz,
  getQuizAttempts,
  startQuizAttempt,
  submitQuizAttempt,
} from "../services/activityService";
import type {
  QuizActivity,
  QuizAttempt,
  QuizQuestion,
} from "../types/activities";

export function QuizPage() {
  const { quizId = "" } = useParams();
  const [quiz, setQuiz] = useState<QuizActivity | null>(null);
  const [attempt, setAttempt] = useState<QuizAttempt | null>(null);
  const [history, setHistory] = useState<QuizAttempt[]>([]);
  const [answers, setAnswers] = useState<Record<number, unknown>>({});
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [historyUnavailable, setHistoryUnavailable] = useState(false);
  const [authRequired, setAuthRequired] = useState(false);

  useEffect(() => {
    let active = true;
    getQuiz(quizId)
      .then(async (data) => {
        if (!active) return;
        setQuiz(data);
        try {
          const attempts = await getQuizAttempts(quizId);
          if (active) setHistory(attempts);
        } catch (cause) {
          if (cause instanceof ApiError && cause.status === 403 && active) {
            setHistoryUnavailable(true);
          } else if (active) {
            setError(
              cause instanceof Error
                ? cause.message
                : "Unable to load quiz history.",
            );
          }
        }
      })
      .catch(
        (cause: unknown) =>
          active &&
          setError(
            cause instanceof Error ? cause.message : "Unable to load quiz",
          ),
      )
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [quizId]);

  async function beginAttempt() {
    setError("");
    try {
      const started = await startQuizAttempt(quizId);
      setAttempt(started);
      setAnswers({});
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 403) {
        setAuthRequired(true);
      }
      setError(cause instanceof Error ? cause.message : "Unable to start quiz");
    }
  }

  function answerQuestion(question: QuizQuestion, value: unknown) {
    setAnswers((current) => ({ ...current, [question.id]: value }));
  }

  async function submitAttempt(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!attempt) return;
    setSubmitting(true);
    setError("");
    try {
      const submitted = await submitQuizAttempt(
        attempt.id,
        Object.entries(answers).map(([questionId, response]) => ({
          question_id: Number(questionId),
          response,
        })),
        Math.max(
          0,
          Math.floor(
            (Date.now() - new Date(attempt.started_at).getTime()) / 1000,
          ),
        ),
      );
      setAttempt(submitted);
      setHistory(await getQuizAttempts(quizId));
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 403) {
        setAuthRequired(true);
      }
      setError(
        cause instanceof Error ? cause.message : "Unable to submit quiz",
      );
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) return <LoadingState label="Loading quiz" />;
  if (!quiz) {
    return (
      <EmptyState
        title="Quiz unavailable"
        description={error || "This quiz could not be found."}
      />
    );
  }

  const isSubmitted = attempt?.status === "submitted";
  const progress = isSubmitted
    ? 100
    : attempt
      ? (Object.keys(answers).length / Math.max(attempt.questions.length, 1)) *
        100
      : 0;

  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link
            to="/courses"
            className="text-label-md text-primary hover:underline"
          >
            Courses
          </Link>
          <h1 className="mt-1 font-headline text-headline-lg font-bold">
            {quiz.title}
          </h1>
        </div>
        <div className="flex rounded bg-surface-container p-1">
          <span className="rounded-sm bg-surface px-3 py-1 text-label-md shadow-sm">
            Quiz
          </span>
          <span className="px-3 py-1 text-label-md text-on-surface-variant">
            Results
          </span>
        </div>
      </div>
      {quiz.instructions && (
        <Card className="p-5">
          <p className="text-body-md text-on-surface-variant">
            {quiz.instructions}
          </p>
          <p className="mt-2 text-label-md">
            {quiz.quiz.maximum_marks} points · Pass mark {quiz.quiz.pass_mark}
          </p>
        </Card>
      )}
      {error && (
        <Card
          className="border-error bg-error-container p-4 text-on-error-container"
          role="alert"
        >
          {error}
          {authRequired && (
            <Link className="ml-2 font-semibold underline" to="/login">
              Sign in
            </Link>
          )}
        </Card>
      )}
      {!attempt && (
        <Card className="flex flex-col items-center gap-4 p-8 text-center">
          <p className="text-body-md text-on-surface-variant">
            {quiz.quiz.questions.length} questions · {quiz.quiz.maximum_marks}{" "}
            points
          </p>
          <Button onClick={() => void beginAttempt()}>Start quiz</Button>
          {history.length > 0 && (
            <p className="text-label-md text-on-surface-variant">
              {history.length} previous attempt{history.length === 1 ? "" : "s"}
            </p>
          )}
          {historyUnavailable && (
            <p className="text-body-sm text-on-surface-variant">
              <Link to="/login" className="text-primary underline">
                Sign in
              </Link>{" "}
              to record attempts and see your history.
            </p>
          )}
        </Card>
      )}
      {attempt && !isSubmitted && (
        <form className="flex flex-col gap-5" onSubmit={submitAttempt}>
          <div className="flex flex-col gap-2">
            <div className="flex justify-between text-label-md">
              <span className="text-primary">
                Attempt {attempt.attempt_number} · {Object.keys(answers).length}{" "}
                of {attempt.questions.length} answered
              </span>
              <span>{Math.round(progress)}% complete</span>
            </div>
            <ProgressBar value={progress} label="Quiz attempt progress" />
          </div>
          {attempt.questions.map((question, index) => (
            <QuestionCard
              key={question.id}
              question={question}
              index={index}
              answer={answers[question.id]}
              onAnswer={(value) => answerQuestion(question, value)}
            />
          ))}
          <div className="flex justify-between">
            <Link
              to="/courses"
              className="rounded border border-outline-variant px-4 py-2.5 text-label-lg"
            >
              Leave quiz
            </Link>
            <Button type="submit" disabled={submitting}>
              {submitting ? "Submitting…" : "Submit quiz"}
            </Button>
          </div>
        </form>
      )}
      {isSubmitted && attempt && (
        <>
          <Card className="flex flex-col gap-3 p-6 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <Badge tone={attempt.passed ? "success" : "warning"}>
                {attempt.passed ? "Passed" : "Not passed"} ·{" "}
                {quiz.quiz.pass_mark} point threshold
              </Badge>
              <h2 className="mt-2 font-headline text-headline-md font-bold">
                Score: {attempt.score} / {attempt.maximum_marks} pts
              </h2>
              <p className="text-body-sm text-on-surface-variant">
                {attempt.time_spent_seconds}s · Attempt {attempt.attempt_number}
              </p>
            </div>
            <Button onClick={() => void beginAttempt()}>Retry quiz</Button>
          </Card>
          <Card className="divide-y divide-surface-container-high">
            {attempt.answers.map((answer) => {
              const question = attempt.questions.find(
                (item) => item.id === answer.question_id,
              );
              return (
                <div key={answer.question_id} className="p-4">
                  <p
                    className={
                      answer.is_correct
                        ? "font-title text-tertiary"
                        : "font-title text-error"
                    }
                  >
                    {answer.is_correct ? "Correct" : "Incorrect"} ·{" "}
                    {question?.prompt}
                  </p>
                  {answer.explanation && (
                    <p className="mt-1 text-body-sm text-on-surface-variant">
                      {answer.explanation}
                    </p>
                  )}
                </div>
              );
            })}
          </Card>
        </>
      )}
      {history.length > 0 && (
        <Card className="overflow-hidden">
          <h2 className="border-b border-outline-variant bg-surface-container-low px-4 py-3 font-title text-title-lg">
            Attempt history
          </h2>
          <ul className="divide-y divide-surface-container-high">
            {history.map((item) => (
              <li
                key={item.id}
                className="flex justify-between gap-3 px-4 py-3 text-body-sm"
              >
                <span>Attempt {item.attempt_number}</span>
                <span>
                  {item.score ?? "In progress"} / {item.maximum_marks}
                </span>
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  );
}

function QuestionCard({
  question,
  index,
  answer,
  onAnswer,
}: {
  question: QuizQuestion;
  index: number;
  answer: unknown;
  onAnswer: (value: unknown) => void;
}) {
  const currentAnswer = Array.isArray(answer) ? (answer as string[]) : [];
  return (
    <fieldset className="flex flex-col gap-4 rounded-lg border border-outline-variant bg-surface p-5">
      <div className="flex items-center justify-between gap-2">
        <Badge tone="primary">
          {question.question_type.replaceAll("_", " ")}
        </Badge>
        <span className="text-label-sm text-on-surface-variant">
          {question.marks} points
        </span>
      </div>
      <legend className="font-headline text-headline-sm font-semibold">
        {index + 1}. {question.prompt}
      </legend>
      {question.question_type === "multiple_choice" && (
        <div className="flex flex-col gap-2">
          {question.answer_options.map((option) => {
            const selected = currentAnswer.includes(option.id);
            return (
              <label
                key={option.id}
                className={`flex cursor-pointer items-center gap-3 rounded border p-3 ${
                  selected
                    ? "border-primary bg-primary-tint"
                    : "border-outline-variant hover:bg-surface-container-low"
                }`}
              >
                <input
                  type="checkbox"
                  checked={selected}
                  onChange={() =>
                    onAnswer(
                      selected
                        ? currentAnswer.filter((id) => id !== option.id)
                        : [...currentAnswer, option.id],
                    )
                  }
                />
                <span className="font-mono text-mono-md">{option.text}</span>
              </label>
            );
          })}
        </div>
      )}
      {question.question_type === "true_false" && (
        <div className="grid grid-cols-2 gap-3">
          {[true, false].map((value) => (
            <label
              key={String(value)}
              className="flex cursor-pointer items-center justify-center gap-2 rounded border border-outline-variant p-3 hover:bg-surface-container-low"
            >
              <input
                type="radio"
                name={`question-${question.id}`}
                checked={answer === value}
                onChange={() => onAnswer(value)}
              />
              {value ? "True" : "False"}
            </label>
          ))}
        </div>
      )}
      {question.question_type === "short_answer" && (
        <label className="flex flex-col gap-2 text-label-md">
          Your answer
          <input
            className="min-h-10 rounded border border-outline-variant bg-surface-container-low px-3 font-mono text-mono-md focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            value={typeof answer === "string" ? answer : ""}
            onChange={(event) => onAnswer(event.target.value)}
          />
        </label>
      )}
    </fieldset>
  );
}
