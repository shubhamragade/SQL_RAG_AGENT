import { useState } from 'react';
import { ArrowUpDown, ChevronDown, ChevronUp } from 'lucide-react';
import { AgentBadge } from './AgentBadge';
import { TableData, AgentType } from '@/types/chat';
import { cn } from '@/lib/utils';

interface TableResultProps {
  data: TableData;
  agent: AgentType;
  sql?: string;
}

export function TableResult({ data, agent, sql }: TableResultProps) {
  const [sortColumn, setSortColumn] = useState<string | null>(null);
  const [sortDirection, setSortDirection] = useState<'asc' | 'desc'>('asc');
  const [showSql, setShowSql] = useState(false);

  const handleSort = (column: string) => {
    if (sortColumn === column) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortColumn(column);
      setSortDirection('asc');
    }
  };

  const sortedRows = [...data.rows].sort((a, b) => {
    if (!sortColumn) return 0;
    const aVal = a[sortColumn];
    const bVal = b[sortColumn];

    if (typeof aVal === 'number' && typeof bVal === 'number') {
      return sortDirection === 'asc' ? aVal - bVal : bVal - aVal;
    }

    const aStr = String(aVal);
    const bStr = String(bVal);
    return sortDirection === 'asc'
      ? aStr.localeCompare(bStr)
      : bStr.localeCompare(aStr);
  });

  return (
    <div className="result-card animate-fade-in">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <AgentBadge agent={agent} />
          <span className="text-xs text-muted-foreground">
            {data.rows.length} rows
          </span>
        </div>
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

      {(showSql || data.rows.length === 0) && sql && (
        <div className="mb-4">
          {data.rows.length === 0 && (
            <div className="text-sm text-muted-foreground mb-2 italic">
              No results found. Executed query:
            </div>
          )}
          <pre className="bg-muted/50 rounded-lg p-3 text-xs font-mono text-muted-foreground overflow-x-auto scrollbar-thin">
            {sql}
          </pre>
        </div>
      )}

      {data.rows.length === 0 ? null : (
        <div className="overflow-x-auto scrollbar-thin rounded-lg border border-border">

          <table className="w-full text-sm">
            <thead>
              <tr className="bg-muted/30">
                {data.columns.map((column) => (
                  <th
                    key={column}
                    onClick={() => handleSort(column)}
                    className="px-4 py-3 text-left font-medium text-muted-foreground cursor-pointer hover:text-foreground transition-colors group"
                  >
                    <div className="flex items-center gap-2">
                      {column}
                      <ArrowUpDown className={cn(
                        "w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity",
                        sortColumn === column && "opacity-100 text-primary"
                      )} />
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {sortedRows.map((row, index) => (
                <tr
                  key={index}
                  className="border-t border-border hover:bg-muted/20 transition-colors"
                >
                  {data.columns.map((column) => (
                    <td key={column} className="px-4 py-3 text-foreground/90">
                      {row[column]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
