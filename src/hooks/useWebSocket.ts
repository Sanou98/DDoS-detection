import { useState, useEffect, useCallback, useRef } from 'react';
import { NetworkEvent } from '../types';
import { io, Socket } from 'socket.io-client';

interface UseWebSocketOptions {
  autoConnect?: boolean;
  eventInterval?: number;
}

const API_URL = 'http://localhost:5000';

export function useWebSocket(options: UseWebSocketOptions = {}) {
  const { autoConnect = true } = options;
  const [isConnected, setIsConnected] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [events, setEvents] = useState<NetworkEvent[]>([]);
  const [latestEvent, setLatestEvent] = useState<NetworkEvent | null>(null);
  const socketRef = useRef<Socket | null>(null);

  const connect = useCallback(() => {
    if (socketRef.current) return;

    console.log('✅ Connexion au WebSocket:', API_URL);
    const socket = io(API_URL, {
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionAttempts: 5
    });

    socket.on('connect', () => {
      console.log('✅ WebSocket connecté!');
      setIsConnected(true);
    });

    socket.on('disconnect', () => {
      console.log('⚠️ WebSocket déconnecté');
      setIsConnected(false);
    });

    // Écouter les nouvelles détections
    socket.on('new_detection', (event: NetworkEvent) => {
      console.log('🚨 Nouvelle alerte reçue:', event.attack_type);
      if (!isPaused) {
        setLatestEvent(event);
        setEvents(prev => [event, ...prev].slice(0, 100));
      }
    });

    // Écouter les mises à jour des stats
    socket.on('stats_update', (stats: any) => {
      console.log('📊 Stats mises à jour:', stats);
    });

    socketRef.current = socket;

    // Charger les alertes existantes
    fetch(`${API_URL}/api/recent-alerts?limit=50`)
      .then(res => res.json())
      .then(data => {
        console.log(`📊 ${data.total} alertes chargées`);
        setEvents(data.alerts || []);
        if (data.alerts && data.alerts.length > 0) {
          setLatestEvent(data.alerts[0]);
        }
      })
      .catch(err => console.error('❌ Erreur chargement alertes:', err));
  }, [isPaused]);

  const disconnect = useCallback(() => {
    if (socketRef.current) {
      socketRef.current.disconnect();
      socketRef.current = null;
    }
    setIsConnected(false);
  }, []);

  const pause = useCallback(() => {
    setIsPaused(true);
  }, []);

  const resume = useCallback(() => {
    setIsPaused(false);
  }, []);

  const clearEvents = useCallback(() => {
    setEvents([]);
    setLatestEvent(null);
  }, []);

  useEffect(() => {
    if (autoConnect) {
      connect();
    }

    return () => {
      disconnect();
    };
  }, [autoConnect, connect, disconnect]);

  return {
    isConnected,
    isPaused,
    events,
    latestEvent,
    connect,
    disconnect,
    pause,
    resume,
    clearEvents
  };
}
