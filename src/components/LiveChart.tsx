import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { TimeSeriesData } from '../types';

interface LiveChartProps {
  data: TimeSeriesData[];
  title: string;
  showAnomaly?: boolean;
}

export function LiveChart({ data, title, showAnomaly = true }: LiveChartProps) {
  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp);
    return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`;
  };

  const formatValue = (value: number) => {
    if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
    if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
    return value.toString();
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={data}>
            <defs>
              <linearGradient id="colorPackets" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="hsl(var(--chart-1))" stopOpacity={0.3}/>
                <stop offset="95%" stopColor="hsl(var(--chart-1))" stopOpacity={0}/>
              </linearGradient>
              <linearGradient id="colorAnomaly" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="hsl(var(--destructive))" stopOpacity={0.3}/>
                <stop offset="95%" stopColor="hsl(var(--destructive))" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
            <XAxis 
              dataKey="timestamp" 
              tickFormatter={formatTime}
              stroke="hsl(var(--muted-foreground))"
            />
            <YAxis 
              tickFormatter={formatValue}
              stroke="hsl(var(--muted-foreground))"
            />
            <Tooltip 
              contentStyle={{
                backgroundColor: 'hsl(var(--popover))',
                border: '1px solid hsl(var(--border))',
                borderRadius: '8px'
              }}
              labelFormatter={(label) => formatTime(label as string)}
              formatter={(value: number) => [formatValue(value), '']}
            />
            <Legend />
            <Area 
              type="monotone" 
              dataKey="packets" 
              stroke="hsl(var(--chart-1))" 
              fillOpacity={1}
              fill="url(#colorPackets)"
              name="Packets/sec"
            />
            {showAnomaly && (
              <Line
                type="monotone"
                dataKey="anomalyScore"
                stroke="hsl(var(--destructive))"
                strokeWidth={2}
                dot={false}
                name="Anomaly Score"
                yAxisId="right"
              />
            )}
            <YAxis 
              yAxisId="right" 
              orientation="right"
              domain={[0, 1]}
              stroke="hsl(var(--muted-foreground))"
            />
          </AreaChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
