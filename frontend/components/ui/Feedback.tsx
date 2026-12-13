import type { ReactNode } from "react";

type FeedbackTone = "success" | "warning" | "error" | "info";

type FeedbackProps = {
  children: ReactNode;
  tone?: FeedbackTone;
};

export default function Feedback({ children, tone = "info" }: FeedbackProps) {
  return <div className={`ui-feedback ui-feedback-${tone}`}>{children}</div>;
}
