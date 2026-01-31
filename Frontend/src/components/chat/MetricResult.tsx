import { useState } from 'react';
import { ChevronDown, ChevronUp } from 'lucide-react';
import { AgentBadge } from './AgentBadge';
import { AgentType } from '@/types/chat';

interface MetricResultProps {
    label: string;
    value: string | number;
    agent: AgentType;
    sql?: string;
}

export function MetricResult({ label, value, agent, sql }: MetricResultProps) {
    const [showSql, setShowSql] = useState(false);

    return (
        <div className="result-card animate-fade-in">
            <div className="flex items-center justify-between mb-2">
                <AgentBadge agent={agent} />
                {sql && (
                    <button
                        onClick={() => setShowSql(!showSql)}
                        className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground transition-colors"
                    >
                        {showSql ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                        {showSql ? 'Hide SQL' : 'Show SQL'}
                    </button>
                )}
            </div>

            {showSql && sql && (
                <pre className="bg-muted/50 rounded-lg p-3 mb-4 text-xs font-mono text-muted-foreground overflow-x-auto scrollbar-thin">
                    {sql}
                </pre>
            )}

            <div className="py-4 text-center">
                <div className="text-sm text-muted-foreground uppercase tracking-wider font-medium mb-1">
                    {label}
                </div>
                <div className="text-4xl font-bold text-primary tracking-tight">
                    {value}
                </div>
            </div>
        </div>
    );
}
