import { Database, FileText, Zap, Menu } from 'lucide-react';

interface ChatHeaderProps {
  onToggleSidebar?: () => void;
}

export function ChatHeader({ onToggleSidebar }: ChatHeaderProps) {
  return (
    <header className="border-b border-border bg-card/50 backdrop-blur-sm sticky top-0 z-10">
      <div className="max-w-4xl mx-auto px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          {onToggleSidebar && (
            <button
              onClick={onToggleSidebar}
              className="p-2 rounded-lg hover:bg-muted transition-colors lg:hidden"
            >
              <Menu className="w-5 h-5" />
            </button>
          )}

          <div className="flex items-center gap-2">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary to-accent flex items-center justify-center glow-primary">
              <Zap className="w-5 h-5 text-primary-foreground" />
            </div>
            <div>
              <h1 className="font-semibold text-foreground">DataNexus AI</h1>
              <p className="text-xs text-muted-foreground">Intelligent Data Assistant</p>
            </div>
          </div>
        </div>

        <div className="hidden sm:flex items-center gap-2">
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-rag/10 border border-rag/20">
            <FileText className="w-3.5 h-3.5 text-rag" />
            <span className="text-xs font-medium text-rag">RAG</span>
          </div>
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-sql/10 border border-sql/20">
            <Database className="w-3.5 h-3.5 text-sql" />
            <span className="text-xs font-medium text-sql">SQL</span>
          </div>
        </div>
      </div>
    </header>
  );
}
