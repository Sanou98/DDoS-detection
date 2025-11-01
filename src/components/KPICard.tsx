import { ReactNode } from 'react';
import { Card, CardContent } from './ui/card';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface KPICardProps {
  title: string;
  value: string | number;
  icon: ReactNode;
  trend?: number;
  suffix?: string;
  onClick?: () => void;
}

export function KPICard({ title, value, icon, trend, suffix, onClick }: KPICardProps) {
  const getTrendIcon = () => {
    if (!trend) return <Minus className="w-4 h-4" />;
    if (trend > 0) return <TrendingUp className="w-4 h-4" />;
    return <TrendingDown className="w-4 h-4" />;
  };

  const getTrendColor = () => {
    if (!trend) return 'text-muted-foreground';
    if (trend > 0) return 'text-red-500';
    return 'text-green-500';
  };

  return (
    <Card 
      className={`${onClick ? 'cursor-pointer hover:border-primary transition-colors' : ''}`}
      onClick={onClick}
    >
      <CardContent className="p-6">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <p className="text-muted-foreground mb-2">{title}</p>
            <div className="flex items-baseline gap-2">
              <h2 className="m-0">
                {typeof value === 'number' ? value.toLocaleString() : value}
              </h2>
              {suffix && <span className="text-muted-foreground">{suffix}</span>}
            </div>
            
            {trend !== undefined && (
              <div className={`flex items-center gap-1 mt-2 ${getTrendColor()}`}>
                {getTrendIcon()}
                <span>{Math.abs(trend)}%</span>
              </div>
            )}
          </div>
          
          <div className="text-primary opacity-20">
            {icon}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
