"use client";

import { FormEvent, useEffect, useState } from "react";
import RequireAuth from "@/components/RequireAuth";
import { useAuth } from "@/lib/auth-context";
import Markdown from "@/components/Markdown";
import {
  Alert,
  Badge,
  Button,
  ButtonLink,
  Card,
  EmptyState,
  Label,
  Spinner,
  Textarea,
} from "@/components/ui";
import * as api from "@/lib/api";
import { ApiError, type Job, type Resume } from "@/lib/api";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

function CareerAiAssistantContent() {
  const { user } = useAuth();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [resumes, setResumes] = useState<Resume[]>([]);
  const [selectedJobId, setSelectedJobId] = useState<number | null>(null);
  const [selectedResumeId, setSelectedResumeId] = useState<number | null>(null);

  const [conversation, setConversation] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [initializing, setInitializing] = useState(true);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || (user.role !== "student" && user.role !== "admin")) {
      setInitializing(false);
      return;
    }

    let cancelled = false;
    setInitializing(true);
    setError(null);

    Promise.all([api.getJobs(), api.getResumes()])
      .then(([jobList, resumeList]) => {
        if (cancelled) return;
        setJobs(jobList);
        setResumes(resumeList);
        if (jobList.length > 0) setSelectedJobId(jobList[0].id);
        if (resumeList.length > 0) setSelectedResumeId(resumeList[0].id);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(
            err instanceof ApiError
              ? err.message
              : "Failed to load jobs and resumes."
          );
        }
      })
      .finally(() => {
        if (!cancelled) setInitializing(false);
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || !selectedJobId || !selectedResumeId) return;

    setSending(true);
    setError(null);
    try {
      const response = await api.askAssistant(
        selectedJobId,
        selectedResumeId,
        trimmed
      );
      setConversation((prev) => [
        ...prev,
        { role: "user", content: trimmed },
        { role: "assistant", content: response.answer },
      ]);
      setInput("");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Career assistant is unavailable right now."
      );
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="space-y-6">
      <Card className="space-y-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h1 className="text-xl font-semibold text-slate-900 dark:text-slate-100">
            Career AI Assistant
          </h1>
          <Badge tone="warning">
            Persistent History &amp; Citations · Phase 4
          </Badge>
        </div>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Ask career, skill-gap, and job-fit questions grounded in your selected
          resume and job posting using the Phase 1 RAG assistant.
        </p>
      </Card>

      {error && <Alert tone="warning">{error}</Alert>}

      {initializing ? (
        <div className="flex justify-center py-12">
          <Spinner />
        </div>
      ) : jobs.length === 0 || resumes.length === 0 ? (
        <EmptyState
          title="Resume and job required"
          description="Upload at least one resume and ensure a job posting exists to start asking the Career Assistant."
          action={
            <div className="flex gap-2">
              <ButtonLink href="/resumes" variant="primary" size="sm">
                Upload Resume →
              </ButtonLink>
              <ButtonLink href="/jobs" variant="secondary" size="sm">
                Browse Jobs →
              </ButtonLink>
            </div>
          }
        />
      ) : (
        <>
          <Card className="grid gap-4 sm:grid-cols-2">
            <div>
              <Label>Target Job</Label>
              <select
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950"
                value={selectedJobId ?? ""}
                onChange={(e) => {
                  setSelectedJobId(Number(e.target.value));
                  setConversation([]);
                }}
              >
                {jobs.map((job) => (
                  <option key={job.id} value={job.id}>
                    {job.title} — {job.company}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <Label>Resume Context</Label>
              <select
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-950"
                value={selectedResumeId ?? ""}
                onChange={(e) => {
                  setSelectedResumeId(Number(e.target.value));
                  setConversation([]);
                }}
              >
                {resumes.map((resume) => (
                  <option key={resume.id} value={resume.id}>
                    {resume.original_filename}
                  </option>
                ))}
              </select>
            </div>
          </Card>

          <Card className="space-y-4">
            {conversation.length === 0 ? (
              <p className="text-sm text-slate-500">
                Session history is kept in memory during this session. Ask a
                question below (for example: &ldquo;Which missing skill should I
                prioritize first?&rdquo;).
              </p>
            ) : (
              <div className="max-h-[45vh] space-y-3 overflow-y-auto pr-1">
                {conversation.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`rounded-lg p-3 text-sm ${
                      msg.role === "user"
                        ? "ml-auto max-w-xl bg-brand-50 text-slate-900 dark:bg-slate-800 dark:text-slate-100"
                        : "mr-auto max-w-2xl bg-slate-100 text-slate-900 dark:bg-slate-800/70 dark:text-slate-100"
                    }`}
                  >
                    <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">
                      {msg.role === "user" ? "You" : "Assistant"}
                    </p>
                    <Markdown>{msg.content}</Markdown>
                  </div>
                ))}
              </div>
            )}

            <form onSubmit={sendMessage} className="space-y-3 border-t border-slate-200 pt-4 dark:border-slate-800">
              <Textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about your skill gaps, resume alignment, or career development..."
                rows={3}
                disabled={sending}
              />
              <div className="flex items-center justify-between">
                <Button
                  type="submit"
                  variant="primary"
                  loading={sending}
                  disabled={!input.trim()}
                >
                  {sending ? "Thinking..." : "Ask Assistant"}
                </Button>
                <ButtonLink href="/student/dashboard" variant="ghost" size="sm">
                  Back to Dashboard →
                </ButtonLink>
              </div>
            </form>
          </Card>
        </>
      )}
    </div>
  );
}

export default function CareerAiAssistantPage() {
  return (
    <RequireAuth allowedRoles={["student", "admin"]}>
      <CareerAiAssistantContent />
    </RequireAuth>
  );
}
