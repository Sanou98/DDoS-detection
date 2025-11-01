import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { GeoData } from '../types';

interface GeoMapProps {
  data: GeoData[];
}

export function GeoMap({ data }: GeoMapProps) {
  const maxCount = Math.max(...data.map(d => d.count));

  const getHeatColor = (count: number) => {
    const intensity = count / maxCount;
    if (intensity > 0.7) return 'bg-red-500';
    if (intensity > 0.4) return 'bg-orange-500';
    return 'bg-yellow-500';
  };

  const getSize = (count: number) => {
    const intensity = count / maxCount;
    if (intensity > 0.7) return 'w-6 h-6';
    if (intensity > 0.4) return 'w-4 h-4';
    return 'w-3 h-3';
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Attack Sources (Geographic)</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="relative w-full h-[400px] bg-accent rounded-lg overflow-hidden">
          {/* Simplified world map representation */}
          <div className="absolute inset-0 flex items-center justify-center">
            <svg viewBox="0 0 1000 500" className="w-full h-full opacity-20">
              <path
                d="M 50 250 Q 150 200 250 250 T 450 250 Q 550 200 650 250 T 850 250 Q 900 280 950 250"
                stroke="currentColor"
                strokeWidth="2"
                fill="none"
              />
              <path
                d="M 100 150 Q 200 100 300 150 T 500 150 Q 600 100 700 150 T 900 150"
                stroke="currentColor"
                strokeWidth="2"
                fill="none"
              />
              <path
                d="M 100 350 Q 200 300 300 350 T 500 350 Q 600 300 700 350 T 900 350"
                stroke="currentColor"
                strokeWidth="2"
                fill="none"
              />
            </svg>
          </div>

          {/* Attack sources as dots */}
          {data.map((location, index) => {
            // Simple positioning based on country (mock positions)
            const positions: Record<string, { x: number; y: number }> = {
              'US': { x: 20, y: 35 },
              'CN': { x: 75, y: 40 },
              'RU': { x: 65, y: 25 },
              'BR': { x: 35, y: 70 },
              'DE': { x: 50, y: 30 },
              'FR': { x: 48, y: 32 },
              'GB': { x: 48, y: 28 },
              'IN': { x: 70, y: 50 },
              'JP': { x: 85, y: 38 },
              'SN': { x: 45, y: 50 }
            };

            const pos = positions[location.country] || { x: 50, y: 50 };

            return (
              <div
                key={location.country}
                className="absolute group cursor-pointer"
                style={{
                  left: `${pos.x}%`,
                  top: `${pos.y}%`,
                  transform: 'translate(-50%, -50%)'
                }}
              >
                <div className={`${getSize(location.count)} ${getHeatColor(location.count)} rounded-full opacity-60 group-hover:opacity-100 transition-opacity animate-pulse`} />
                
                {/* Tooltip on hover */}
                <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap">
                  <div className="bg-popover border border-border rounded-lg px-3 py-2 shadow-lg">
                    <p className="m-0">
                      {location.country}: <span>{location.count} attacks</span>
                    </p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Legend */}
        <div className="mt-4 flex items-center justify-center gap-6">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 bg-yellow-500 rounded-full" />
            <span className="text-muted-foreground">Low</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-orange-500 rounded-full" />
            <span className="text-muted-foreground">Medium</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-5 h-5 bg-red-500 rounded-full" />
            <span className="text-muted-foreground">High</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
