export type AgentType = 'rag' | 'sql';
export type OutputFormat = 'text' | 'table' | 'chart';
export type ChartType = 'bar' | 'line' | 'pie';

export interface ChartData {
  type: ChartType;
  data: Record<string, string | number>[];
  xKey: string;
  yKey: string;
  title?: string;
}

export interface TableData {
  columns: string[];
  rows: Record<string, string | number>[];
}

export interface QueryResult {
  type: OutputFormat;
  content?: string;
  table?: TableData;
  chart?: ChartData;
  agent: AgentType;
  sql?: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  result?: QueryResult;
  isLoading?: boolean;
}

export interface ChatState {
  messages: Message[];
  isLoading: boolean;
}
