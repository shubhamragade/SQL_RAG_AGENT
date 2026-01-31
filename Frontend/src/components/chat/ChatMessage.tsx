import { User, Bot } from 'lucide-react';
import { Message } from '@/types/chat';
import { ResultRenderer } from './ResultRenderer';
import { SkeletonResult } from './LoadingIndicator';
import { cn } from '@/lib/utils';
import { format } from 'date-fns';

interface ChatMessageProps {
  message: Message;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.role === 'user';

  return (
    <div
      className={cn(
        "flex gap-3 animate-fade-in",
        isUser ? "flex-row-reverse" : "flex-row"
      )}
    >
      <div
        className={cn(
          "flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center",
          isUser ? "bg-primary" : "bg-accent"
        )}
      >
        {isUser ? (
          <User className="w-4 h-4 text-primary-foreground" />
        ) : (
          <Bot className="w-4 h-4 text-accent-foreground" />
        )}
      </div>

      <div className={cn("flex flex-col gap-1 max-w-[80%]", isUser && "items-end")}>
        <div
          className={cn(
            "message-bubble",
            isUser ? "message-user" : "message-assistant"
          )}
        >
          <p className="text-sm leading-relaxed">{message.content}</p>
        </div>

        {message.isLoading && <SkeletonResult />}
        
        {message.result && <ResultRenderer result={message.result} />}

        <span className="text-xs text-muted-foreground px-2">
          {format(message.timestamp, 'HH:mm')}
        </span>
      </div>
    </div>
  );
}
