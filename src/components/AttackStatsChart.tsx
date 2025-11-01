import { useMemo } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { NetworkEvent } from '../types';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

interface AttackStatsChartProps {
  events: NetworkEvent[];
}

const ATTACK_COLORS = {
  'UDP_flood': '#3b82f6',
  'SYN_flood': '#8b5cf6',
  'HTTP_flooding': '#ec4899',
  'DNS_amplification': '#f59e0b',
  'ICMP_flood': '#10b981',
  'NTP_amplification': '#ef4444',
};

export function AttackStatsChart({ events }: AttackStatsChartProps) {
  // Calculer les statistiques par type d'attaque
  const attackStats = useMemo(() => {
    const stats: Record<string, { count: number; avgScore: number; totalScore: number }> = {};
    
    events.forEach(event => {
      const type = event.attack_type;
      if (!stats[type]) {
        stats[type] = { count: 0, avgScore: 0, totalScore: 0 };
      }
      stats[type].count += 1;
      stats[type].totalScore += event.model_score;
    });
    
    // Calculer les moyennes
    Object.keys(stats).forEach(type => {
      stats[type].avgScore = stats[type].totalScore / stats[type].count;
    });
    
    return Object.entries(stats).map(([type, data]) => ({
      name: type.replace(/_/g, ' '),
      type: type,
      Attaques: data.count,
      'Score moyen': Math.round(data.avgScore * 100)
    }));
  }, [events]);

  // Données pour le graphique circulaire
  const pieData = useMemo(() => {
    return attackStats.map(stat => ({
      name: stat.name,
      value: stat.Attaques
    }));
  }, [attackStats]);

  // Statistiques des scores des modèles
  const modelScoresStats = useMemo(() => {
    if (events.length === 0) return [];
    
    let annTotal = 0, cnnTotal = 0, lstmTotal = 0, ensembleTotal = 0;
    let count = 0;
    
    events.forEach(event => {
      if (event.model_scores) {
        annTotal += event.model_scores.ann;
        cnnTotal += event.model_scores.cnn;
        lstmTotal += event.model_scores.lstm;
        ensembleTotal += event.model_scores.ensemble;
        count++;
      }
    });
    
    if (count === 0) return [];
    
    return [
      { name: 'ANN', score: Math.round((annTotal / count) * 100) },
      { name: 'CNN', score: Math.round((cnnTotal / count) * 100) },
      { name: 'LSTM', score: Math.round((lstmTotal / count) * 100) },
      { name: 'Ensemble', score: Math.round((ensembleTotal / count) * 100) }
    ];
  }, [events]);

  if (events.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Statistiques des attaques</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-center text-muted-foreground py-8">
            Aucune donnée disponible
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <>
      {/* Graphique à barres - Types d'attaques */}
      <Card>
        <CardHeader>
          <CardTitle>Distribution des attaques par type</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={attackStats}>
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis 
                dataKey="name" 
                className="text-xs"
                angle={-45}
                textAnchor="end"
                height={80}
              />
              <YAxis className="text-xs" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'hsl(var(--card))', 
                  border: '1px solid hsl(var(--border))' 
                }}
              />
              <Legend />
              <Bar 
                dataKey="Attaques" 
                fill="#3b82f6" 
                radius={[8, 8, 0, 0]}
              />
              <Bar 
                dataKey="Score moyen" 
                fill="#10b981" 
                radius={[8, 8, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Graphique circulaire - Répartition */}
      <Card>
        <CardHeader>
          <CardTitle>Répartition des types d'attaques</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                outerRadius={100}
                fill="#8884d8"
                dataKey="value"
              >
                {pieData.map((entry, index) => {
                  const colors = Object.values(ATTACK_COLORS);
                  return <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />;
                })}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Performances des modèles */}
      <Card>
        <CardHeader>
          <CardTitle>Scores moyens des modèles Deep Learning</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={modelScoresStats} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
              <XAxis type="number" domain={[0, 100]} className="text-xs" />
              <YAxis dataKey="name" type="category" className="text-xs" width={80} />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'hsl(var(--card))', 
                  border: '1px solid hsl(var(--border))' 
                }}
                formatter={(value) => `${value}%`}
              />
              <Bar dataKey="score" fill="#8b5cf6" radius={[0, 8, 8, 0]}>
                {modelScoresStats.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`}
                    fill={
                      entry.name === 'ANN' ? '#3b82f6' :
                      entry.name === 'CNN' ? '#8b5cf6' :
                      entry.name === 'LSTM' ? '#ec4899' :
                      '#10b981'
                    }
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </>
  );
}
