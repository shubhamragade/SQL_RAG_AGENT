import { Database, FileText } from 'lucide-react';
import { AgentType } from '@/types/chat';
import { cn } from '@/lib/utils';

interface AgentBadgeProps {
  agent: AgentType;
  className?: string;
}

export function AgentBadge({ agent, className }: AgentBadgeProps) {
  const isRag = agent === 'rag';
  
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium transition-all',
        isRag ? 'badge-rag' : 'badge-sql',
        className
      )}
    >
      {isRag ? (
        <FileText className="w-3 h-3" />
      ) : (
        <Database className="w-3 h-3" />
      )}
      {isRag ? 'RAG Agent' : 'SQL Agent'}
    </span>
  );
}
