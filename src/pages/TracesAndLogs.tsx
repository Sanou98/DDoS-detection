import { useState, useMemo } from 'react';
import { NetworkEvent, FilterState } from '../types';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Badge } from '../components/ui/badge';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../components/ui/table';
import { Search, Download, Filter, X } from 'lucide-react';
import { toast } from 'sonner';

interface TracesAndLogsProps {
  events: NetworkEvent[];
  onEventClick: (event: NetworkEvent) => void;
}

export function TracesAndLogs({ events, onEventClick }: TracesAndLogsProps) {
  const [filters, setFilters] = useState<FilterState>({
    search: '',
    ipAddress: '',
    country: 'all',
    attackType: 'all',
    status: 'all',
    scoreRange: [0, 100],
    timeframe: '24h'
  });

  const filteredEvents = useMemo(() => {
    return events.filter(event => {
      // Search filter
      if (filters.search) {
        const searchLower = filters.search.toLowerCase();
        if (!event.src_ip.includes(searchLower) &&
            !event.dst_ip.includes(searchLower) &&
            !event.event_id.toLowerCase().includes(searchLower) &&
            !event.src_asn.toLowerCase().includes(searchLower)) {
          return false;
        }
      }

      // IP filter
      if (filters.ipAddress && !event.src_ip.includes(filters.ipAddress)) {
        return false;
      }

      // Country filter
      if (filters.country !== 'all' && event.src_country !== filters.country) {
        return false;
      }

      // Attack type filter
      if (filters.attackType !== 'all' && event.attack_type !== filters.attackType) {
        return false;
      }

      // Status filter
      if (filters.status !== 'all' && event.status !== filters.status) {
        return false;
      }

      // Score range filter
      const scorePercent = event.model_score * 100;
      if (scorePercent < filters.scoreRange[0] || scorePercent > filters.scoreRange[1]) {
        return false;
      }

      return true;
    });
  }, [events, filters]);

  const handleExportCSV = () => {
    // Create CSV content
    const headers = ['ID événement', 'Horodatage', 'IP source', 'Pays source', 'IP dest', 'Port dest', 'Protocole', 'Type attaque', 'Score', 'Statut'];
    const rows = filteredEvents.map(event => [
      event.event_id,
      event.timestamp,
      event.src_ip,
      event.src_country,
      event.dst_ip,
      event.dst_port,
      event.protocol,
      event.attack_type,
      (event.model_score * 100).toFixed(2),
      event.status
    ]);

    const csv = [headers, ...rows].map(row => row.join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `evenements-ddos-${new Date().toISOString()}.csv`;
    a.click();
    
    toast.success(`${filteredEvents.length} événements exportés en CSV`);
  };

  const clearFilters = () => {
    setFilters({
      search: '',
      ipAddress: '',
      country: 'all',
      attackType: 'all',
      status: 'all',
      scoreRange: [0, 100],
      timeframe: '24h'
    });
  };

  const uniqueCountries = Array.from(new Set(events.map(e => e.src_country))).sort();

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'new': return 'bg-red-500';
      case 'acknowledged': return 'bg-yellow-500';
      case 'mitigated': return 'bg-green-500';
      default: return 'bg-gray-500';
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 0.9) return 'text-red-500';
    if (score >= 0.75) return 'text-orange-500';
    return 'text-yellow-500';
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="m-0">Traces & Logs</h2>
          <p className="text-muted-foreground m-0">Filtrage avancé et recherche d'événements</p>
        </div>
        <Button onClick={handleExportCSV}>
          <Download className="w-4 h-4 mr-2" />
          Exporter CSV ({filteredEvents.length})
        </Button>
      </div>

      {/* Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <span className="flex items-center gap-2">
              <Filter className="w-5 h-5" />
              Filtres
            </span>
            {(filters.search || filters.ipAddress || filters.country !== 'all' || 
              filters.attackType !== 'all' || filters.status !== 'all') && (
              <Button variant="ghost" size="sm" onClick={clearFilters}>
                <X className="w-4 h-4 mr-2" />
                Effacer les filtres
              </Button>
            )}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-4 gap-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
              <Input
                placeholder="Rechercher événements..."
                value={filters.search}
                onChange={(e) => setFilters({ ...filters, search: e.target.value })}
                className="pl-10"
              />
            </div>

            <Input
              placeholder="Filtrer par IP..."
              value={filters.ipAddress}
              onChange={(e) => setFilters({ ...filters, ipAddress: e.target.value })}
            />

            <Select 
              value={filters.country} 
              onValueChange={(value) => setFilters({ ...filters, country: value })}
            >
              <SelectTrigger>
                <SelectValue placeholder="Pays" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Tous les pays</SelectItem>
                {uniqueCountries.map(country => (
                  <SelectItem key={country} value={country}>{country}</SelectItem>
                ))}
              </SelectContent>
            </Select>

            <Select 
              value={filters.attackType} 
              onValueChange={(value: any) => setFilters({ ...filters, attackType: value })}
            >
              <SelectTrigger>
                <SelectValue placeholder="Type d'attaque" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Tous les types</SelectItem>
                <SelectItem value="UDP_flood">UDP Flood</SelectItem>
                <SelectItem value="SYN_flood">SYN Flood</SelectItem>
                <SelectItem value="HTTP_flooding">HTTP Flooding</SelectItem>
                <SelectItem value="DNS_amplification">DNS Amplification</SelectItem>
                <SelectItem value="ICMP_flood">ICMP Flood</SelectItem>
              </SelectContent>
            </Select>

            <Select 
              value={filters.status} 
              onValueChange={(value: any) => setFilters({ ...filters, status: value })}
            >
              <SelectTrigger>
                <SelectValue placeholder="Statut" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Tous les statuts</SelectItem>
                <SelectItem value="new">Nouveau</SelectItem>
                <SelectItem value="acknowledged">Acquitté</SelectItem>
                <SelectItem value="mitigated">Mitigé</SelectItem>
              </SelectContent>
            </Select>

            <Select 
              value={filters.timeframe} 
              onValueChange={(value: any) => setFilters({ ...filters, timeframe: value })}
            >
              <SelectTrigger>
                <SelectValue placeholder="Période" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="5m">5 dernières minutes</SelectItem>
                <SelectItem value="1h">Dernière heure</SelectItem>
                <SelectItem value="24h">24 dernières heures</SelectItem>
                <SelectItem value="7d">7 derniers jours</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Results Table */}
      <Card>
        <CardHeader>
          <CardTitle>
            Événements ({filteredEvents.length} sur {events.length})
          </CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-auto max-h-[600px]">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Horodatage</TableHead>
                  <TableHead>ID événement</TableHead>
                  <TableHead>Source</TableHead>
                  <TableHead>Destination</TableHead>
                  <TableHead>Type d'attaque</TableHead>
                  <TableHead>Protocole</TableHead>
                  <TableHead>Score</TableHead>
                  <TableHead>Statut</TableHead>
                  <TableHead>Taux de paquets</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredEvents.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={9} className="text-center text-muted-foreground py-12">
                      Aucun événement ne correspond aux filtres actuels
                    </TableCell>
                  </TableRow>
                ) : (
                  filteredEvents.map((event) => (
                    <TableRow 
                      key={event.event_id} 
                      className="cursor-pointer hover:bg-accent"
                      onClick={() => onEventClick(event)}
                    >
                      <TableCell>
                        {new Date(event.timestamp).toLocaleString('fr-FR')}
                      </TableCell>
                      <TableCell>
                        <code className="text-xs">{event.event_id.substring(0, 16)}...</code>
                      </TableCell>
                      <TableCell>
                        <div>
                          <div>{event.src_ip}</div>
                          <div className="text-muted-foreground">{event.src_country}</div>
                        </div>
                      </TableCell>
                      <TableCell>
                        {event.dst_ip}:{event.dst_port}
                      </TableCell>
                      <TableCell>
                        <Badge variant="outline">
                          {event.attack_type.replace(/_/g, ' ')}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge>{event.protocol}</Badge>
                      </TableCell>
                      <TableCell>
                        <span className={getScoreColor(event.model_score)}>
                          {(event.model_score * 100).toFixed(0)}
                        </span>
                      </TableCell>
                      <TableCell>
                        <Badge className={getStatusColor(event.status)}>
                          {event.status}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        {event.packet_rate.toLocaleString()}
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
