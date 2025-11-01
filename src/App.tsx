import { useState, useEffect } from 'react';
import { DashboardLayout } from './components/DashboardLayout';
import { AttackInspector } from './components/AttackInspector';
import { Dashboard } from './pages/Dashboard';
import { TracesAndLogs } from './pages/TracesAndLogs';
import { ModelsAndAI } from './pages/ModelsAndAI';
import { Reports } from './pages/Reports';
import { Settings } from './pages/Settings';
import { Login } from './pages/Login';
import { NetworkEvent } from './types';
import { generateInitialEvents } from './lib/mock-data';
import { useWebSocket } from './hooks/useWebSocket';
import { Toaster } from './components/ui/sonner';
import { toast } from 'sonner@2.0.3';

type Page = 'dashboard' | 'traces' | 'models' | 'reports' | 'settings';

interface User {
  username: string;
  role: string;
}

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState<User | null>(null);
  const [currentPage, setCurrentPage] = useState<Page>('dashboard');
  const [selectedEvent, setSelectedEvent] = useState<NetworkEvent | null>(null);
  const [allEvents, setAllEvents] = useState<NetworkEvent[]>([]);
  
  const { 
    isConnected, 
    isPaused, 
    events: liveEvents, 
    latestEvent,
    pause, 
    resume, 
    clearEvents 
  } = useWebSocket({ 
    autoConnect: isAuthenticated, 
    eventInterval: 5000 
  });

  // Initialize with some historical events
  useEffect(() => {
    if (isAuthenticated) {
      const initialEvents = generateInitialEvents(20);
      setAllEvents(initialEvents);
    }
  }, [isAuthenticated]);

  // Merge live events with existing events
  useEffect(() => {
    setAllEvents(prev => {
      const combined = [...liveEvents, ...prev];
      // Remove duplicates and keep most recent 200 events
      const unique = Array.from(new Map(combined.map(e => [e.event_id, e])).values());
      return unique
        .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime())
        .slice(0, 200);
    });
  }, [liveEvents]);

  // Afficher une notification toast pour les nouveaux événements à haute priorité
  useEffect(() => {
    if (isAuthenticated && latestEvent && latestEvent.model_score >= 0.85 && !isPaused) {
      toast.error(`Nouvelle attaque critique détectée : ${latestEvent.attack_type.replace(/_/g, ' ')}`, {
        description: `Source : ${latestEvent.src_ip} (${latestEvent.src_country})`,
        action: {
          label: 'Voir',
          onClick: () => setSelectedEvent(latestEvent)
        }
      });
    }
  }, [latestEvent, isAuthenticated, isPaused]);

  const handleEventClick = (event: NetworkEvent) => {
    setSelectedEvent(event);
  };

  const handleBack = () => {
    setSelectedEvent(null);
  };

  const handleAcknowledge = (eventId: string) => {
    setAllEvents(prev => prev.map(e => 
      e.event_id === eventId ? { ...e, status: 'acknowledged' as const } : e
    ));
    toast.success('Alerte acquittée');
  };

  const handleMitigate = (eventId: string) => {
    setAllEvents(prev => prev.map(e => 
      e.event_id === eventId ? { ...e, status: 'mitigated' as const } : e
    ));
    toast.success('Actions de mitigation initiées');
  };

  const handleNavigate = (page: string) => {
    setCurrentPage(page as Page);
    setSelectedEvent(null);
  };

  const handleLogin = (username: string, password: string) => {
    // Simuler différents rôles selon le compte
    const role = username === 'admin' ? 'Administrateur' : 'Analyste SOC';
    setUser({ username, role });
    setIsAuthenticated(true);
    toast.success(`Bienvenue ${username}`, {
      description: `Connexion réussie en tant que ${role}`
    });
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setUser(null);
    setCurrentPage('dashboard');
    setSelectedEvent(null);
    setAllEvents([]);
    toast.info('Déconnexion réussie');
  };

  const renderPage = () => {
    // If viewing attack details, show inspector
    if (selectedEvent) {
      return (
        <AttackInspector
          event={selectedEvent}
          onBack={handleBack}
          onAcknowledge={() => handleAcknowledge(selectedEvent.event_id)}
          onMitigate={() => handleMitigate(selectedEvent.event_id)}
        />
      );
    }

    // Otherwise show the selected page
    switch (currentPage) {
      case 'dashboard':
        return (
          <Dashboard
            events={allEvents}
            onEventClick={handleEventClick}
            onAcknowledge={handleAcknowledge}
            isPaused={isPaused}
            onPause={pause}
            onResume={resume}
            onClearEvents={clearEvents}
          />
        );
      case 'traces':
        return (
          <TracesAndLogs
            events={allEvents}
            onEventClick={handleEventClick}
          />
        );
      case 'models':
        return <ModelsAndAI />;
      case 'reports':
        return <Reports />;
      case 'settings':
        return <Settings />;
      default:
        return null;
    }
  };

  // Afficher la page de connexion si non authentifié
  if (!isAuthenticated) {
    return (
      <>
        <Login onLogin={handleLogin} />
        <Toaster position="top-right" />
      </>
    );
  }

  return (
    <>
      <DashboardLayout
        currentPage={currentPage}
        onNavigate={handleNavigate}
        isLive={isConnected && !isPaused}
        lastEventTime={latestEvent?.timestamp}
        user={user}
        onLogout={handleLogout}
      >
        {renderPage()}
      </DashboardLayout>
      <Toaster position="top-right" />
    </>
  );
}
