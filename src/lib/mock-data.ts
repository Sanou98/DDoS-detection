import { NetworkEvent, KPIMetrics, TimeSeriesData, GeoData, AttackType } from '../types';

const countries = ['US', 'CN', 'RU', 'BR', 'DE', 'FR', 'GB', 'IN', 'JP', 'KR', 'SN'];
const attackTypes: AttackType[] = ['UDP_flood', 'SYN_flood', 'HTTP_flooding', 'DNS_amplification', 'ICMP_flood', 'NTP_amplification'];
const protocols = ['UDP', 'TCP', 'HTTP', 'ICMP'] as const;

export function generateMockEvent(): NetworkEvent {
  const attackType = attackTypes[Math.floor(Math.random() * attackTypes.length)];
  const country = countries[Math.floor(Math.random() * countries.length)];
  
  return {
    event_id: `evt_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
    timestamp: new Date().toISOString(),
    src_ip: `${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}.${Math.floor(Math.random() * 255)}`,
    src_asn: `AS${Math.floor(Math.random() * 99999)}`,
    src_country: country,
    dst_ip: `10.0.0.${Math.floor(Math.random() * 255)}`,
    dst_port: [80, 443, 53, 123, 22][Math.floor(Math.random() * 5)],
    protocol: protocols[Math.floor(Math.random() * protocols.length)],
    packet_rate: Math.floor(Math.random() * 200000) + 50000,
    byte_rate: Math.floor(Math.random() * 20000000) + 5000000,
    flow_hash: `sha256_${Math.random().toString(36).substr(2, 16)}`,
    model_score: Math.random() * 0.4 + 0.6, // 0.6 to 1.0
    attack_type: attackType,
    status: ['new', 'new', 'new', 'acknowledged'][Math.floor(Math.random() * 4)] as any,
    meta: {
      pcap_url: `/pcap/${Date.now()}.pcap`,
      notes: ''
    }
  };
}

export function generateInitialEvents(count: number = 20): NetworkEvent[] {
  const events: NetworkEvent[] = [];
  const now = Date.now();
  
  for (let i = 0; i < count; i++) {
    const event = generateMockEvent();
    event.timestamp = new Date(now - Math.random() * 3600000).toISOString();
    events.push(event);
  }
  
  return events.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
}

export function generateKPIMetrics(): KPIMetrics {
  return {
    activeAttacks: Math.floor(Math.random() * 15) + 5,
    packetsPerSec: Math.floor(Math.random() * 500000) + 100000,
    requestsPerSec: Math.floor(Math.random() * 50000) + 10000,
    blockedIPs: Math.floor(Math.random() * 200) + 50,
    modelPrecision: 0.92 + Math.random() * 0.06
  };
}

export function generateTimeSeriesData(points: number = 30): TimeSeriesData[] {
  const data: TimeSeriesData[] = [];
  const now = Date.now();
  
  for (let i = points; i >= 0; i--) {
    data.push({
      timestamp: new Date(now - i * 60000).toISOString(),
      packets: Math.floor(Math.random() * 300000) + 100000,
      anomalyScore: Math.random() * 0.4 + 0.3,
      requests: Math.floor(Math.random() * 50000) + 10000
    });
  }
  
  return data;
}

export function generateGeoData(): GeoData[] {
  const geoData: GeoData[] = [
    { country: 'US', lat: 37.0902, lng: -95.7129, count: Math.floor(Math.random() * 100) + 20 },
    { country: 'CN', lat: 35.8617, lng: 104.1954, count: Math.floor(Math.random() * 150) + 30 },
    { country: 'RU', lat: 61.5240, lng: 105.3188, count: Math.floor(Math.random() * 120) + 25 },
    { country: 'BR', lat: -14.2350, lng: -51.9253, count: Math.floor(Math.random() * 80) + 15 },
    { country: 'DE', lat: 51.1657, lng: 10.4515, count: Math.floor(Math.random() * 60) + 10 },
    { country: 'FR', lat: 46.2276, lng: 2.2137, count: Math.floor(Math.random() * 50) + 8 },
    { country: 'GB', lat: 55.3781, lng: -3.4360, count: Math.floor(Math.random() * 45) + 7 },
    { country: 'IN', lat: 20.5937, lng: 78.9629, count: Math.floor(Math.random() * 90) + 18 },
    { country: 'JP', lat: 36.2048, lng: 138.2529, count: Math.floor(Math.random() * 40) + 6 },
    { country: 'SN', lat: 14.4974, lng: -14.4524, count: Math.floor(Math.random() * 30) + 5 }
  ];
  
  return geoData;
}
