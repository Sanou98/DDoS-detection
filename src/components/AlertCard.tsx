import { NetworkEvent } from '../types';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { Card, CardContent } from './ui/card';
import { AlertTriangle, CheckCircle, Shield, Clock } from 'lucide-react';
import { ModelScores } from './ModelScores';

interface AlertCardProps {
  event: NetworkEvent;
  onClick?: () => void;
  onAcknowledge?: () => void;
  compact?: boolean;
}

export function AlertCard({ event, onClick, onAcknowledge, compact = false }: AlertCardProps) {
  const getScoreColor = (score: number) => {
    if (score >= 0.9) return 'bg-red-500';
    if (score >= 0.75) return 'bg-orange-500';
    return 'bg-yellow-500';
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'new': return 'bg-red-500';
      case 'acknowledged': return 'bg-yellow-500';
      case 'mitigated': return 'bg-green-500';
      case 'false_positive': return 'bg-gray-500';
      default: return 'bg-blue-500';
    }
  };

  const formatAttackType = (type: string) => {
    return type.replace(/_/g, ' ').toUpperCase();
  };

  const getTimeSince = (timestamp: string) => {
    const seconds = Math.floor((Date.now() - new Date(timestamp).getTime()) / 1000);
    if (seconds < 60) return `il y a ${seconds}s`;
    if (seconds < 3600) return `il y a ${Math.floor(seconds / 60)}m`;
    return `il y a ${Math.floor(seconds / 3600)}h`;
  };

  if (compact) {
    return (
      <div 
        className="flex items-center gap-4 p-3 border-b border-border hover:bg-accent cursor-pointer transition-colors"
        onClick={onClick}
      >
        <div className="flex items-center gap-3 flex-1">
          <div className={`w-2 h-2 rounded-full ${getStatusColor(event.status)}`} />
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <span className="truncate">{event.src_ip}</span>
              <Badge variant="outline">{formatAttackType(event.attack_type)}</Badge>
            </div>
            <p className="text-muted-foreground m-0">{getTimeSince(event.timestamp)}</p>
          </div>
        </div>
        
        <div className="flex items-center gap-3">
          <div className={`px-2 py-1 rounded text-white ${getScoreColor(event.model_score)}`}>
            {(event.model_score * 100).toFixed(0)}
          </div>
          <span className="text-muted-foreground">{event.packet_rate.toLocaleString()} pkt/s</span>
        </div>
      </div>
    );
  }

  return (
    <Card className="hover:border-primary transition-colors cursor-pointer" onClick={onClick}>
      <CardContent className="p-4">
        <div className="flex items-start justify-between mb-4">
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-destructive" />
            <div>
              <h4 className="m-0">{formatAttackType(event.attack_type)}</h4>
              <p className="text-muted-foreground m-0">{event.event_id}</p>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <Badge className={getStatusColor(event.status)}>
              {event.status.toUpperCase()}
            </Badge>
            <div className={`px-3 py-1 rounded text-white ${getScoreColor(event.model_score)}`}>
              {(event.model_score * 100).toFixed(0)}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-4">
          <div>
            <p className="text-muted-foreground m-0">IP source</p>
            <p className="m-0">{event.src_ip}</p>
          </div>
          <div>
            <p className="text-muted-foreground m-0">Destination</p>
            <p className="m-0">{event.dst_ip}:{event.dst_port}</p>
          </div>
          <div>
            <p className="text-muted-foreground m-0">Pays</p>
            <p className="m-0">{event.src_country} · {event.src_asn}</p>
          </div>
          <div>
            <p className="text-muted-foreground m-0">Protocole</p>
            <p className="m-0">{event.protocol}</p>
          </div>
        </div>

        {/* Model Scores */}
        <ModelScores event={event} />

        <div className="flex items-center justify-between pt-4 border-t border-border mt-4">
          <div className="flex items-center gap-2 text-muted-foreground">
            <Clock className="w-4 h-4" />
            <span>{getTimeSince(event.timestamp)}</span>
          </div>

          {event.status === 'new' && onAcknowledge && (
            <Button 
              size="sm" 
              onClick={(e) => {
                e.stopPropagation();
                onAcknowledge();
              }}
            >
              <CheckCircle className="w-4 h-4 mr-2" />
              Acquitter
            </Button>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
