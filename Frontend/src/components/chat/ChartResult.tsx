import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import { AgentBadge } from './AgentBadge';
import { ChartData, AgentType } from '@/types/chat';

interface ChartResultProps {
  data: ChartData;
  agent: AgentType;
}

const CHART_COLORS = [
  'hsl(174, 72%, 50%)',
  'hsl(262, 83%, 65%)',
  'hsl(38, 92%, 50%)',
  'hsl(142, 71%, 45%)',
  'hsl(0, 72%, 51%)',
];

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-card border border-border rounded-lg p-3 shadow-lg">
        <p className="text-sm font-medium text-foreground">{label}</p>
        {payload.map((entry: any, index: number) => (
          <p key={index} className="text-sm text-muted-foreground">
            {entry.name}: <span className="text-foreground font-medium">{entry.value}</span>
          </p>
        ))}
      </div>
    );
  }
  return null;
};

export function ChartResult({ data, agent }: ChartResultProps) {
  const renderChart = () => {
    switch (data.type) {
      case 'bar':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data.data}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(214, 32%, 91%)" />
              <XAxis 
                dataKey={data.xKey} 
                stroke="hsl(215, 16%, 47%)"
                tick={{ fill: 'hsl(215, 16%, 47%)', fontSize: 12 }}
              />
              <YAxis 
                stroke="hsl(215, 16%, 47%)"
                tick={{ fill: 'hsl(215, 16%, 47%)', fontSize: 12 }}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend 
                wrapperStyle={{ paddingTop: 16 }}
                iconType="circle"
              />
              <Bar 
                dataKey={data.yKey} 
                fill={CHART_COLORS[0]}
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        );

      case 'line':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data.data}>
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(214, 32%, 91%)" />
              <XAxis 
                dataKey={data.xKey} 
                stroke="hsl(215, 16%, 47%)"
                tick={{ fill: 'hsl(215, 16%, 47%)', fontSize: 12 }}
              />
              <YAxis 
                stroke="hsl(215, 16%, 47%)"
                tick={{ fill: 'hsl(215, 16%, 47%)', fontSize: 12 }}
              />
              <Tooltip content={<CustomTooltip />} />
              <Legend 
                wrapperStyle={{ paddingTop: 16 }}
                iconType="circle"
              />
              <Line 
                type="monotone" 
                dataKey={data.yKey} 
                stroke={CHART_COLORS[0]}
                strokeWidth={2}
                dot={{ fill: CHART_COLORS[0], strokeWidth: 2 }}
                activeDot={{ r: 6, fill: CHART_COLORS[0] }}
              />
            </LineChart>
          </ResponsiveContainer>
        );

      case 'pie':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={data.data}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={2}
                dataKey={data.yKey}
                nameKey={data.xKey}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                labelLine={{ stroke: 'hsl(215, 16%, 47%)' }}
              >
                {data.data.map((_, index) => (
                  <Cell 
                    key={`cell-${index}`} 
                    fill={CHART_COLORS[index % CHART_COLORS.length]}
                  />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
              <Legend 
                wrapperStyle={{ paddingTop: 16 }}
                iconType="circle"
              />
            </PieChart>
          </ResponsiveContainer>
        );
    }
  };

  return (
    <div className="result-card animate-fade-in">
      <div className="flex items-center gap-2 mb-4">
        <AgentBadge agent={agent} />
        {data.title && (
          <span className="text-sm font-medium text-foreground">
            {data.title}
          </span>
        )}
      </div>
      {renderChart()}
    </div>
  );
}
