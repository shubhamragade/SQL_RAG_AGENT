import { useState, useCallback, useRef, useEffect } from 'react';
import { Message, QueryResult } from '@/types/chat';
import { sendQuery } from '@/lib/api';
import { useToast } from '@/hooks/use-toast';

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const { toast } = useToast();

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, scrollToBottom]);

  const sendMessage = useCallback(async (content: string) => {
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content,
      timestamp: new Date(),
    };

    const assistantMessageId = `assistant-${Date.now()}`;
    const loadingMessage: Message = {
      id: assistantMessageId,
      role: 'assistant',
      content: 'Analyzing your query...',
      timestamp: new Date(),
      isLoading: true,
    };

    setMessages((prev) => [...prev, userMessage, loadingMessage]);
    setIsLoading(true);

    try {
      // Call the real backend API
      const result: QueryResult = await sendQuery(content);

      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantMessageId
            ? {
              ...msg,
              content: result.type === 'text'
                ? result.content || 'Here are the results:'
                : 'Here are the results for your query:',
              isLoading: false,
              result,
            }
            : msg
        )
      );
    } catch (error) {
      console.error('Query error:', error);

      const errorMessage = error instanceof Error
        ? error.message
        : 'An unexpected error occurred';

      // Update the loading message with error state
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantMessageId
            ? {
              ...msg,
              content: `Sorry, I encountered an error: ${errorMessage}`,
              isLoading: false,
            }
            : msg
        )
      );

      // Show error toast
      toast({
        variant: 'destructive',
        title: 'Query Failed',
        description: errorMessage,
      });
    } finally {
      setIsLoading(false);
    }
  }, [toast]);

  const clearMessages = useCallback(() => {
    setMessages([]);
  }, []);

  return {
    messages,
    isLoading,
    sendMessage,
    clearMessages,
    messagesEndRef,
  };
}
