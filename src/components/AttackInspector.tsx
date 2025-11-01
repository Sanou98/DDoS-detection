import { useState } from 'react';
import { NetworkEvent } from '../types';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { Textarea } from './ui/textarea';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { 
  ArrowLeft, 
  CheckCircle, 
  Shield, 
  Download, 
  FileText,
  Clock,
  Activity,
  Globe,
  Server
} from 'lucide-react';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { toast } from 'sonner';

interface AttackInspectorProps {
  event: NetworkEvent;
  onBack: () => void;
  onAcknowledge: () => void;
  onMitigate: () => void;
}

export function AttackInspector({ event, onBack, onAcknowledge, onMitigate }: AttackInspectorProps) {
  const [notes, setNotes] = useState(event.meta.notes || '');

  const getScoreColor = (score: number) => {
    if (score >= 0.9) return 'bg-red-500';
    if (score >= 0.75) return 'bg-orange-500';
    return 'bg-yellow-500';
  };

  const duration = () => {
    const seconds = Math.floor((Date.now() - new Date(event.timestamp).getTime()) / 1000);
    const minutes = Math.floor(seconds / 60);
    if (minutes < 1) return `${seconds}s`;
    if (minutes < 60) return `${minutes}m`;
    return `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
  };

  // Mock data for charts
  const protocolData = [
    { name: event.protocol, value: 75 },
    { name: 'Other', value: 25 }
  ];

  const topSourceIPs = [
    { ip: event.src_ip, count: 15234 },
    { ip: '1.2.3.5', count: 8921 },
    { ip: '1.2.3.6', count: 6543 },
    { ip: '1.2.3.7', count: 4321 },
    { ip: '1.2.3.8', count: 2109 }
  ];

  const COLORS = ['hsl(var(--chart-1))', 'hsl(var(--chart-2))', 'hsl(var(--chart-3))', 'hsl(var(--chart-4))'];

  const handleDownloadPCAP = () => {
    toast.success('PCAP download started');
  };

  const handleGenerateReport = () => {
    toast.success('Report generation initiated');
  };

  const handleSaveNotes = () => {
    toast.success('Notes saved');
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" onClick={onBack}>
            <ArrowLeft className="w-4 h-4" />
          </Button>
          <div>
            <h2 className="m-0">Attack Inspector</h2>
            <p className="text-muted-foreground m-0">{event.event_id}</p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <Badge className={`${event.status === 'new' ? 'bg-red-500' : event.status === 'acknowledged' ? 'bg-yellow-500' : 'bg-green-500'}`}>
            {event.status.toUpperCase()}
          </Badge>
          <div className={`px-4 py-2 rounded text-white ${getScoreColor(event.model_score)}`}>
            Score: {(event.model_score * 100).toFixed(0)}
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <Clock className="w-5 h-5 text-muted-foreground" />
              <div>
                <p className="text-muted-foreground m-0">Start Time</p>
                <p className="m-0">{new Date(event.timestamp).toLocaleString()}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <Activity className="w-5 h-5 text-muted-foreground" />
              <div>
                <p className="text-muted-foreground m-0">Duration</p>
                <p className="m-0">{duration()}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <Globe className="w-5 h-5 text-muted-foreground" />
              <div>
                <p className="text-muted-foreground m-0">Source Country</p>
                <p className="m-0">{event.src_country}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <Server className="w-5 h-5 text-muted-foreground" />
              <div>
                <p className="text-muted-foreground m-0">Attack Type</p>
                <p className="m-0">{event.attack_type.replace(/_/g, ' ')}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="overview" className="w-full">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="analysis">Analysis</TabsTrigger>
          <TabsTrigger value="raw">Raw Data</TabsTrigger>
          <TabsTrigger value="actions">Actions</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-6">
          <div className="grid grid-cols-2 gap-6">
            {/* Protocol Breakdown */}
            <Card>
              <CardHeader>
                <CardTitle>Protocol Distribution</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={protocolData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={(entry) => `${entry.name}: ${entry.value}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {protocolData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            {/* Top Source IPs */}
            <Card>
              <CardHeader>
                <CardTitle>Top Source IPs</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={topSourceIPs} layout="horizontal">
                    <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                    <XAxis type="number" stroke="hsl(var(--muted-foreground))" />
                    <YAxis dataKey="ip" type="category" stroke="hsl(var(--muted-foreground))" width={100} />
                    <Tooltip 
                      contentStyle={{
                        backgroundColor: 'hsl(var(--popover))',
                        border: '1px solid hsl(var(--border))',
                        borderRadius: '8px'
                      }}
                    />
                    <Bar dataKey="count" fill="hsl(var(--chart-1))" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>

          {/* Traffic Metrics */}
          <Card>
            <CardHeader>
              <CardTitle>Traffic Metrics</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-3 gap-6">
                <div>
                  <p className="text-muted-foreground m-0">Packet Rate</p>
                  <h3 className="m-0 mt-1">{event.packet_rate.toLocaleString()} pkt/s</h3>
                </div>
                <div>
                  <p className="text-muted-foreground m-0">Byte Rate</p>
                  <h3 className="m-0 mt-1">{(event.byte_rate / 1000000).toFixed(2)} MB/s</h3>
                </div>
                <div>
                  <p className="text-muted-foreground m-0">Destination Port</p>
                  <h3 className="m-0 mt-1">{event.dst_port}</h3>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="analysis" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>ML Model Analysis</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <p className="text-muted-foreground m-0">Confidence Score</p>
                <div className="flex items-center gap-3 mt-2">
                  <div className="flex-1 h-3 bg-muted rounded-full overflow-hidden">
                    <div 
                      className={`h-full ${getScoreColor(event.model_score)}`}
                      style={{ width: `${event.model_score * 100}%` }}
                    />
                  </div>
                  <span>{(event.model_score * 100).toFixed(1)}%</span>
                </div>
              </div>

              <div>
                <p className="text-muted-foreground m-0">Attack Classification</p>
                <p className="m-0 mt-1">{event.attack_type.replace(/_/g, ' ').toUpperCase()}</p>
              </div>

              <div>
                <p className="text-muted-foreground m-0">Flow Hash</p>
                <code className="block mt-1 p-2 bg-muted rounded">{event.flow_hash}</code>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="raw" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Raw Event Data</CardTitle>
            </CardHeader>
            <CardContent>
              <pre className="p-4 bg-muted rounded-lg overflow-auto max-h-96">
                {JSON.stringify(event, null, 2)}
              </pre>
              <div className="mt-4">
                <Button onClick={handleDownloadPCAP}>
                  <Download className="w-4 h-4 mr-2" />
                  Download PCAP
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="actions" className="space-y-6">
          <div className="grid grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {event.status === 'new' && (
                  <Button className="w-full" onClick={onAcknowledge}>
                    <CheckCircle className="w-4 h-4 mr-2" />
                    Acknowledge Alert
                  </Button>
                )}
                {event.status !== 'mitigated' && (
                  <Button className="w-full" variant="destructive" onClick={onMitigate}>
                    <Shield className="w-4 h-4 mr-2" />
                    Mitigate Attack
                  </Button>
                )}
                <Button className="w-full" variant="outline" onClick={handleGenerateReport}>
                  <FileText className="w-4 h-4 mr-2" />
                  Generate Report
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Notes</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <Textarea 
                  placeholder="Add investigation notes..."
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  rows={6}
                />
                <Button onClick={handleSaveNotes}>Save Notes</Button>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
