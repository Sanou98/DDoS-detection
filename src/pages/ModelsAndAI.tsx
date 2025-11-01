import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Progress } from '../components/ui/progress';
import { 
  Brain, 
  TrendingUp, 
  RefreshCw, 
  AlertCircle,
  CheckCircle,
  Activity
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { toast } from 'sonner';

export function ModelsAndAI() {
  const confusionMatrixData = [
    { label: 'Vrai Positif', value: 892, color: 'hsl(var(--chart-1))' },
    { label: 'Vrai Négatif', value: 1045, color: 'hsl(var(--chart-2))' },
    { label: 'Faux Positif', value: 23, color: 'hsl(var(--chart-3))' },
    { label: 'Faux Négatif', value: 11, color: 'hsl(var(--chart-4))' }
  ];

  const performanceMetrics = [
    { metric: 'Exactitude', value: 97.8 },
    { metric: 'Précision', value: 95.2 },
    { metric: 'Rappel', value: 98.8 },
    { metric: 'Score F1', value: 97.0 }
  ];

  const handleRetrain = () => {
    toast.success('Réentraînement du modèle initié');
  };

  const handleRollback = () => {
    toast.info('Retour à la version précédente du modèle');
  };

  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="m-0">Modèles & IA</h2>
          <p className="text-muted-foreground m-0">Surveillance et gestion des modèles d'apprentissage profond</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" onClick={handleRollback}>
            <RefreshCw className="w-4 h-4 mr-2" />
            Restaurer
          </Button>
          <Button onClick={handleRetrain}>
            <Brain className="w-4 h-4 mr-2" />
            Réentraîner le modèle
          </Button>
        </div>
      </div>

      {/* Model Status */}
      <div className="grid grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-muted-foreground m-0">Version du modèle</p>
                <h3 className="m-0 mt-1">v2.4.1</h3>
              </div>
              <Brain className="w-8 h-8 text-primary opacity-20" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-muted-foreground m-0">Statut</p>
                <div className="flex items-center gap-2 mt-1">
                  <CheckCircle className="w-5 h-5 text-green-500" />
                  <span>Actif</span>
                </div>
              </div>
              <Activity className="w-8 h-8 text-primary opacity-20" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-muted-foreground m-0">Dernier entraînement</p>
                <h4 className="m-0 mt-1">Il y a 2 jours</h4>
              </div>
              <RefreshCw className="w-8 h-8 text-primary opacity-20" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-muted-foreground m-0">Score de dérive</p>
                <h3 className="m-0 mt-1 text-green-500">0.12</h3>
              </div>
              <TrendingUp className="w-8 h-8 text-primary opacity-20" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Performance du modèle</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {performanceMetrics.map((item) => (
              <div key={item.metric}>
                <div className="flex items-center justify-between mb-2">
                  <span>{item.metric}</span>
                  <span>{item.value}%</span>
                </div>
                <Progress value={item.value} className="h-2" />
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Matrice de confusion</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={confusionMatrixData}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis 
                  dataKey="label" 
                  stroke="hsl(var(--muted-foreground))"
                  angle={-15}
                  textAnchor="end"
                  height={80}
                />
                <YAxis stroke="hsl(var(--muted-foreground))" />
                <Tooltip 
                  contentStyle={{
                    backgroundColor: 'hsl(var(--popover))',
                    border: '1px solid hsl(var(--border))',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="value">
                  {confusionMatrixData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Feature Importance */}
      <Card>
        <CardHeader>
          <CardTitle>Importance des caractéristiques</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[
              { feature: 'Taux de paquets', importance: 92 },
              { feature: 'Taux d\'octets', importance: 85 },
              { feature: 'Entropie du protocole', importance: 78 },
              { feature: 'Diversité d\'IP source', importance: 71 },
              { feature: 'Motif de scan de port', importance: 65 },
              { feature: 'Motif temporel', importance: 58 }
            ].map((item) => (
              <div key={item.feature}>
                <div className="flex items-center justify-between mb-2">
                  <span>{item.feature}</span>
                  <span className="text-muted-foreground">{item.importance}%</span>
                </div>
                <div className="h-2 bg-muted rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-primary"
                    style={{ width: `${item.importance}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Model Versions History */}
      <Card>
        <CardHeader>
          <CardTitle>Historique des versions du modèle</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {[
              { version: 'v2.4.1', date: '16/10/2025', accuracy: 97.8, status: 'actif' },
              { version: 'v2.4.0', date: '10/10/2025', accuracy: 97.2, status: 'archivé' },
              { version: 'v2.3.5', date: '05/10/2025', accuracy: 96.8, status: 'archivé' },
              { version: 'v2.3.0', date: '28/09/2025', accuracy: 95.9, status: 'archivé' }
            ].map((model) => (
              <div 
                key={model.version}
                className="flex items-center justify-between p-4 border border-border rounded-lg"
              >
                <div className="flex items-center gap-4">
                  <div>
                    <h4 className="m-0">{model.version}</h4>
                    <p className="text-muted-foreground m-0">{model.date}</p>
                  </div>
                  <Badge variant={model.status === 'actif' ? 'default' : 'outline'}>
                    {model.status}
                  </Badge>
                </div>
                <div className="flex items-center gap-4">
                  <div>
                    <p className="text-muted-foreground m-0">Exactitude</p>
                    <p className="m-0">{model.accuracy}%</p>
                  </div>
                  {model.status !== 'actif' && (
                    <Button variant="outline" size="sm">Restaurer</Button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Drift Monitoring */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Data Drift Monitoring</CardTitle>
            <Badge variant="outline" className="bg-green-500/10 text-green-500">
              Healthy
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-3 gap-6">
            <div>
              <p className="text-muted-foreground m-0">Input Distribution Drift</p>
              <div className="flex items-center gap-2 mt-2">
                <Progress value={12} className="flex-1" />
                <span>0.12</span>
              </div>
            </div>
            <div>
              <p className="text-muted-foreground m-0">Prediction Drift</p>
              <div className="flex items-center gap-2 mt-2">
                <Progress value={8} className="flex-1" />
                <span>0.08</span>
              </div>
            </div>
            <div>
              <p className="text-muted-foreground m-0">Concept Drift</p>
              <div className="flex items-center gap-2 mt-2">
                <Progress value={15} className="flex-1" />
                <span>0.15</span>
              </div>
            </div>
          </div>
          
          <div className="mt-6 p-4 bg-muted rounded-lg flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-blue-500 shrink-0 mt-0.5" />
            <div>
              <p className="m-0">All drift metrics are within acceptable thresholds. The model is performing well on current data distributions.</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
