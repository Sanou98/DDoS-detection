export interface NetworkEvent {
  event_id: string;
  timestamp: string;
  src_ip: string;
  src_asn: string;
  src_country: string;
  dst_ip: string;
  dst_port: number;
  protocol: 'UDP' | 'TCP' | 'HTTP' | 'ICMP';
  packet_rate: number;
  byte_rate: number;
  flow_hash: string;
  model_score: number;
  attack_type: AttackType;
  status: AlertStatus;
  model_scores?: {
    ann: number;
    cnn: number;
    lstm: number;
    ensemble: number;
  };
  meta: {
    pcap_url?: string;
    notes?: string;
  };
}

export type AttackType = 
  | 'UDP_flood' 
  | 'SYN_flood' 
  | 'HTTP_flooding' 
  | 'DNS_amplification'
  | 'ICMP_flood'
  | 'NTP_amplification';

export type AlertStatus = 'new' | 'acknowledged' | 'mitigated' | 'false_positive';

export interface KPIMetrics {
  activeAttacks: number;
  packetsPerSec: number;
  requestsPerSec: number;
  blockedIPs: number;
  modelPrecision: number;
}

export interface TimeSeriesData {
  timestamp: string;
  packets: number;
  anomalyScore: number;
  requests: number;
}

export interface GeoData {
  country: string;
  lat: number;
  lng: number;
  count: number;
}

export interface UserRole {
  role: 'viewer' | 'analyst' | 'admin';
  permissions: string[];
}

export interface FilterState {
  search: string;
  ipAddress: string;
  country: string;
  attackType: AttackType | 'all';
  status: AlertStatus | 'all';
  scoreRange: [number, number];
  timeframe: '5m' | '1h' | '24h' | '7d' | 'custom';
  dateRange?: [Date, Date];
}
