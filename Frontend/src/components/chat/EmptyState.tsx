import { Database, FileText, BarChart3, Table2, MessageSquare } from 'lucide-react';

interface ExampleQuery {
  icon: React.ReactNode;
  text: string;
  type: 'rag' | 'sql';
}

const exampleQueries: ExampleQuery[] = [
  {
    icon: <Database className="w-4 h-4" />,
    text: "Show all databases",
    type: 'sql',
  },
  {
    icon: <Database className="w-4 h-4" />,
    text: "Work on banking_case",
    type: 'sql',
  },
  {
    icon: <Table2 className="w-4 h-4" />,
    text: "How many customers are there?",
    type: 'sql',
  },
  {
    icon: <Database className="w-4 h-4" />,
    text: "Find duplicate customers",
    type: 'sql',
  },
];

interface EmptyStateProps {
  onSelectQuery: (query: string) => void;
}

export function EmptyState({ onSelectQuery }: EmptyStateProps) {
  return (
    <div className="flex-1 flex flex-col items-center justify-center px-4 py-12 animate-fade-in">
      <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-primary to-accent flex items-center justify-center mb-6 glow-primary">
        <MessageSquare className="w-10 h-10 text-primary-foreground" />
      </div>

      <h2 className="text-2xl font-semibold text-foreground mb-2">
        How can I help you today?
      </h2>
      <p className="text-muted-foreground text-center max-w-md mb-8">
        Ask questions about your documents or query your database. I'll automatically route your request to the right agent.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-2xl">
        {exampleQueries.map((query, index) => (
          <button
            key={index}
            onClick={() => onSelectQuery(query.text)}
            className="flex items-start gap-3 p-4 rounded-xl border border-border bg-card hover:bg-muted/50 hover:border-primary/30 transition-all text-left group"
          >
            <div className={`p-2 rounded-lg ${query.type === 'rag' ? 'bg-rag/10 text-rag' : 'bg-sql/10 text-sql'}`}>
              {query.icon}
            </div>
            <span className="text-sm text-foreground/80 group-hover:text-foreground transition-colors">
              {query.text}
            </span>
          </button>
        ))}
      </div>

      <div className="flex items-center gap-4 mt-10">
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <div className="w-2 h-2 rounded-full bg-rag" />
          RAG Agent: Document queries
        </div>
        <div className="flex items-center gap-2 text-xs text-muted-foreground">
          <div className="w-2 h-2 rounded-full bg-sql" />
          SQL Agent: Database queries
        </div>
      </div>
    </div>
  );
}
