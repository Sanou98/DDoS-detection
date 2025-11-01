import { useState, useEffect } from 'react';
import { KPICard } from '../components/KPICard';
import { AlertCard } from '../components/AlertCard';
import { LiveChart } from '../components/LiveChart';
import { GeoMap } from '../components/GeoMap';
import { AttackStatsChart } from '../components/AttackStatsChart';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { ScrollArea } from '../components/ui/scroll-area';
import { NetworkEvent, KPIMetrics, TimeSeriesData, GeoData } from '../types';
import { generateKPIMetrics, generateTimeSeriesData, generateGeoData } from '../lib/mock-data';
import { 
  Shield, 
  Activity, 
  TrendingUp, 
  Users, 
  Target,
  Pause,
  Play,
  Trash2
} from 'lucide-react';
import { toast } from 'sonner';

interface DashboardProps {
  events: NetworkEvent[];
  onEventClick: (event: NetworkEvent) => void;
  onAcknowledge: (eventId: string) => void;
  isPaused: boolean;
  onPause: () => void;
  onResume: () => void;
  onClearEvents: () => void;
}

export function Dashboard({ 
  events, 
  onEventClick, 
  onAcknowledge,
  isPaused,
  onPause,
  onResume,
  onClearEvents
}: DashboardProps) {
  const [kpiMetrics, setKpiMetrics] = useState<KPIMetrics>(generateKPIMetrics());
  const [timeSeriesData, setTimeSeriesData] = useState<TimeSeriesData[]>(generateTimeSeriesData());
  const [geoData, setGeoData] = useState<GeoData[]>(generateGeoData());

  // Calculer les KPIs réels à partir des événements
  useEffect(() => {
    if (events.length === 0) return;

    const activeAttacks = events.filter(e => e.status === 'new').length;
    const totalPackets = events.reduce((sum, e) => sum + (e.packet_rate || 0), 0);
    const avgPacketsPerSec = totalPackets / events.length;
    
    // Calculer la précision moyenne des modèles
    let totalScore = 0;
    let scoreCount = 0;
    events.forEach(e => {
      if (e.model_scores) {
        totalScore += e.model_scores.ensemble;
        scoreCount++;
      }
    });
    const avgPrecision = scoreCount > 0 ? totalScore / scoreCount : 0.95;

    // IPs uniques bloquées
    const uniqueIPs = new Set(events.map(e => e.src_ip)).size;

    setKpiMetrics({
      activeAttacks,
      packetsPerSec: avgPacketsPerSec,
      requestsPerSec: Math.floor(avgPacketsPerSec * 0.3), // Estimation
      blockedIPs: uniqueIPs,
      modelPrecision: avgPrecision
    });
  }, [events]);

  // Update time series data periodically
  useEffect(() => {
    const interval = setInterval(() => {
      setTimeSeriesData(prev => {
        const newData = [...prev.slice(1), {
          timestamp: new Date().toISOString(),
          packets: Math.floor(Math.random() * 300000) + 100000,
          anomalyScore: Math.random() * 0.4 + 0.3,
          requests: Math.floor(Math.random() * 50000) + 10000
        }];
        return newData;
      });
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const handleAcknowledgeAll = () => {
    const newEvents = events.filter(e => e.status === 'new');
    toast.success(`${newEvents.length} alertes acquittées`);
  };

  const activeAlerts = events.filter(e => e.status === 'new').length;

  return (
    <div className="p-6 space-y-6">
      {/* Top Actions Bar */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="m-0">Tableau de bord des opérations de sécurité</h2>
          <p className="text-muted-foreground m-0">Détection et surveillance DDoS en temps réel</p>
        </div>
        <div className="flex items-center gap-3">
          <Button 
            variant={isPaused ? "default" : "outline"} 
            onClick={isPaused ? onResume : onPause}
          >
            {isPaused ? <Play className="w-4 h-4 mr-2" /> : <Pause className="w-4 h-4 mr-2" />}
            {isPaused ? 'Reprendre' : 'Pause'} Flux
          </Button>
          <Button variant="outline" onClick={onClearEvents}>
            <Trash2 className="w-4 h-4 mr-2" />
            Effacer événements
          </Button>
          {activeAlerts > 0 && (
            <Button onClick={handleAcknowledgeAll}>
              Tout acquitter ({activeAlerts})
            </Button>
          )}
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-5 gap-4">
        <KPICard
          title="Attaques actives"
          value={kpiMetrics.activeAttacks}
          icon={<Shield className="w-8 h-8" />}
          trend={12}
        />
        <KPICard
          title="Paquets/sec"
          value={(kpiMetrics.packetsPerSec / 1000).toFixed(1)}
          suffix="K"
          icon={<Activity className="w-8 h-8" />}
          trend={8}
        />
        <KPICard
          title="Requêtes/sec"
          value={(kpiMetrics.requestsPerSec / 1000).toFixed(1)}
          suffix="K"
          icon={<TrendingUp className="w-8 h-8" />}
          trend={-3}
        />
        <KPICard
          title="IPs bloquées"
          value={kpiMetrics.blockedIPs}
          icon={<Users className="w-8 h-8" />}
          trend={15}
        />
        <KPICard
          title="Précision modèle"
          value={(kpiMetrics.modelPrecision * 100).toFixed(1)}
          suffix="%"
          icon={<Target className="w-8 h-8" />}
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-3 gap-6">
        {/* Live Alerts Feed - 2 columns */}
        <div className="col-span-2 space-y-6">
          <LiveChart 
            data={timeSeriesData} 
            title="Trafic réseau & détection d'anomalies"
            showAnomaly={true}
          />

          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Flux d'alertes actives</CardTitle>
              <div className="flex items-center gap-2">
                <Badge variant={isPaused ? "secondary" : "default"}>
                  {isPaused ? 'En pause' : 'En direct'}
                </Badge>
                <Badge variant="outline">{events.length} événements</Badge>
              </div>
            </CardHeader>
            <CardContent className="p-0">
              <ScrollArea className="h-[500px]">
                <div className="p-4 space-y-3">
                  {events.length === 0 ? (
                    <div className="text-center py-12 text-muted-foreground">
                      <Activity className="w-12 h-12 mx-auto mb-4 opacity-20" />
                      <p className="m-0">Aucune alerte active</p>
                    </div>
                  ) : (
                    events.map(event => (
                      <AlertCard
                        key={event.event_id}
                        event={event}
                        onClick={() => onEventClick(event)}
                        onAcknowledge={() => onAcknowledge(event.event_id)}
                        compact={false}
                      />
                    ))
                  )}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </div>

        {/* Right Sidebar - 1 column */}
        <div className="space-y-6">
          <GeoMap data={geoData} />

          {/* Attack Type Distribution */}
          <Card>
            <CardHeader>
              <CardTitle>Types d'attaques</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {['UDP_flood', 'SYN_flood', 'HTTP_flooding', 'DNS_amplification'].map((type, index) => {
                  const count = events.filter(e => e.attack_type === type).length;
                  const percentage = events.length > 0 ? (count / events.length) * 100 : 0;
                  
                  return (
                    <div key={type}>
                      <div className="flex items-center justify-between mb-2">
                        <span>{type.replace(/_/g, ' ')}</span>
                        <span className="text-muted-foreground">{count}</span>
                      </div>
                      <div className="h-2 bg-muted rounded-full overflow-hidden">
                        <div 
                          className={`h-full ${
                            index === 0 ? 'bg-chart-1' :
                            index === 1 ? 'bg-chart-2' :
                            index === 2 ? 'bg-chart-3' : 'bg-chart-4'
                          }`}
                          style={{ width: `${percentage}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          {/* Top Source Countries */}
          <Card>
            <CardHeader>
              <CardTitle>Pays sources principaux</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {Object.entries(
                  events.reduce((acc, event) => {
                    acc[event.src_country] = (acc[event.src_country] || 0) + 1;
                    return acc;
                  }, {} as Record<string, number>)
                )
                  .sort(([, a], [, b]) => b - a)
                  .slice(0, 5)
                  .map(([country, count]) => (
                    <div key={country} className="flex items-center justify-between">
                      <span>{country}</span>
                      <Badge variant="outline">{count}</Badge>
                    </div>
                  ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Graphiques de statistiques */}
      <div className="space-y-6">
        <h3 className="text-xl font-semibold">Analyses et statistiques</h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <AttackStatsChart events={events} />
        </div>
      </div>
    </div>
  );
}
