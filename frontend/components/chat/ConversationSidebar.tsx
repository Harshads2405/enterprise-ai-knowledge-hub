"use client";

import { useMemo, useState } from "react";
import type { ConversationResponse } from "@/lib/api/conversations";
import Icon from "@/components/ui/Icon";

type ConversationSidebarProps = {
  conversations: ConversationResponse[];
  conversationId: number | null;
  isLoadingConversations: boolean;
  isLoading: boolean;
  onNewConversation: () => void;
  onSelectConversation: (
    conversationId: number,
  ) => void;
};

export default function ConversationSidebar({
  conversations,
  conversationId,
  isLoadingConversations,
  isLoading,
  onNewConversation,
  onSelectConversation,
}: ConversationSidebarProps) {
  const [search, setSearch] = useState("");

  const filteredConversations = useMemo(() => {
    const query = search.trim().toLowerCase();

    return conversations.filter((conversation) =>
      !query || conversation.title.toLowerCase().includes(query),
    );
  }, [conversations, search]);

  const groupedConversations = useMemo(() => {
    return filteredConversations.reduce<Record<string, ConversationResponse[]>>(
      (groups, conversation) => {
        const date = new Date(conversation.updated_at);
        const key = Number.isNaN(date.getTime())
          ? "Recent"
          : date.toDateString() === new Date().toDateString()
            ? "Today"
            : date.toDateString() ===
                new Date(Date.now() - 86400000).toDateString()
              ? "Yesterday"
              : "Earlier";

        groups[key] ??= [];
        groups[key].push(conversation);
        return groups;
      },
      {},
    );
  }, [filteredConversations]);

  return (
    <aside className="conversation-sidebar">
      <div className="conversation-sidebar-header">
        <div>
          <p className="chat-eyebrow">Workspace</p>
          <h2>Conversations</h2>
        </div>

        <button
          type="button"
          className="ui-button ui-button-primary ui-button-sm new-conversation-button"
          onClick={onNewConversation}
        >
          <Icon name="plus" width={16} height={16} />
          New chat
        </button>
      </div>

      <label className="conversation-search">
        <Icon name="search" width={16} height={16} />
        <span className="sr-only">Search conversations</span>
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search conversations"
          type="search"
        />
      </label>

      <div className="conversation-list">
        {isLoadingConversations ? (
          <p className="conversation-list-status">
            Loading conversations...
          </p>
        ) : conversations.length === 0 ? (
          <div className="conversation-list-empty">
            <strong>No conversations yet</strong>
            <span>Start a new chat to build your workspace history.</span>
          </div>
        ) : filteredConversations.length === 0 ? (
          <div className="conversation-list-empty">
            <strong>No matches found</strong>
            <span>Try a different conversation title.</span>
          </div>
        ) : (
          ["Today", "Yesterday", "Earlier", "Recent"].map((group) =>
            groupedConversations[group]?.length ? (
              <div className="conversation-group" key={group}>
                <p className="conversation-group-label">{group}</p>
                {groupedConversations[group].map((conversation) => (
                  <button
                    key={conversation.id}
                    type="button"
                    className={`conversation-item ${
                      conversation.id === conversationId
                        ? "conversation-item-active"
                        : ""
                    }`}
                    onClick={() => onSelectConversation(conversation.id)}
                    disabled={isLoading}
                  >
                    <span className="conversation-item-title">
                      {conversation.title}
                    </span>
                    <span className="conversation-item-id">#{conversation.id}</span>
                  </button>
                ))}
              </div>
            ) : null,
          )
        )}
      </div>
    </aside>
  );
}
