import MessageBubble from "@/components/chat/MessageBubble";
import type {
  FeedbackHandler,
  Message,
} from "@/components/chat/types";

type MessageListProps = {
  messages: Message[];
  isLoading: boolean;
  onFeedback: FeedbackHandler;
  onPromptSelect?: (prompt: string) => void;
};

export default function MessageList({
  messages,
  isLoading,
  onFeedback,
  onPromptSelect,
}: MessageListProps) {
  // Empty chat state
  const isNewConversation =
    messages.length === 1 && messages[0]?.id === "welcome";

  if (messages.length === 0 || isNewConversation) {
    return (
      <div className="chat-empty-state">
        <span className="chat-empty-eyebrow">
          Enterprise AI Copilot
        </span>

        <h2>How can I help?</h2>

        <p>
          Ask questions about your enterprise knowledge, documents, and
          operations.
        </p>

        <div className="chat-empty-capabilities" aria-label="Capabilities">
          <span>Search enterprise knowledge</span>
          <span>Summarize documents</span>
          <span>Answer with sources</span>
        </div>

        <div className="chat-suggested-prompts">
          <p>Try a suggested prompt</p>
          {[
            "Summarize our most recent policy updates",
            "What documents are available in the knowledge base?",
            "Explain the employee leave approval process",
          ].map((prompt) => (
            <button
              key={prompt}
              type="button"
              onClick={() => onPromptSelect?.(prompt)}
              disabled={!onPromptSelect}
            >
              {prompt}
            </button>
          ))}
        </div>
      </div>
    );
  }

  // Messages state
  return (
    <div className="chat-messages">
      {messages.map((message) => (
        <MessageBubble
          key={message.id}
          message={message}
          onFeedback={onFeedback}
        />
      ))}

      {/* Loading state */}
      {isLoading && (
        <div className="message-row message-row-assistant">
          <div className="message-bubble message-assistant chat-loading">
            <span className="chat-loading-label">
              Copilot is thinking
            </span>

            <span className="chat-loading-dots" aria-hidden="true">
              <span />
              <span />
              <span />
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
