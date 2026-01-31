import { QueryResult } from '@/types/chat';
import { TextResult } from './TextResult';
import { TableResult } from './TableResult';
import { ChartResult } from './ChartResult';
import { MetricResult } from './MetricResult';

interface ResultRendererProps {
  result: QueryResult;
}

export function ResultRenderer({ result }: ResultRendererProps) {
  switch (result.type) {
    case 'text':
      return (
        <TextResult
          content={result.content || ''}
          agent={result.agent}
        />
      );

    case 'table':
      if (!result.table) return null;

      // Check for single scalar value (1 row, 1 column)
      if (result.table.rows.length === 1 && result.table.columns.length === 1) {
        const colName = result.table.columns[0];
        const rawValue = result.table.rows[0][colName];
        const value = rawValue !== null && rawValue !== undefined ? rawValue : '-';

        return (
          <MetricResult
            label={colName}
            value={value}
            agent={result.agent}
            sql={result.sql}
          />
        );
      }

      return (
        <TableResult
          data={result.table}
          agent={result.agent}
          sql={result.sql}
        />
      );

    case 'chart':
      return result.chart ? (
        <ChartResult
          data={result.chart}
          agent={result.agent}
        />
      ) : null;

    default:
      return null;
  }
}
