import { AgentBadge } from './AgentBadge';
import { AgentType } from '@/types/chat';

interface TextResultProps {
  content: string;
  agent: AgentType;
}

export function TextResult({ content, agent }: TextResultProps) {
  return (
    <div className="result-card animate-fade-in">
      <div className="flex items-center gap-2 mb-3">
        <AgentBadge agent={agent} />
      </div>
      <p className="text-foreground/90 leading-relaxed whitespace-pre-wrap">
        {content}
      </p>
    </div>
  );
}
