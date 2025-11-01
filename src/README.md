# DDoS Shield - Dashboard de Détection DDoS en Temps Réel

Dashboard opérationnel complet pour les analystes SOC et ingénieurs réseau permettant de surveiller et répondre aux attaques DDoS en temps réel. Construit avec React, TypeScript, Tailwind CSS, et Recharts.

## 🚀 Installation Rapide

```bash
# Installer les dépendances
npm install

# Lancer le serveur de développement
npm run dev
```

**Accès:** http://localhost:3000  
**Connexion:** `admin/admin` ou `analyst/analyst`

📖 **[Guide d'installation complet](INSTALLATION.md)**

## 🎯 Overview

DDoS Shield is a production-ready frontend application designed for SOC engineers and network administrators to:

- Monitor network traffic and detect DDoS attacks in real-time
- Investigate attack details with comprehensive analytics
- Manage alerts with acknowledge and mitigation workflows
- Generate security reports (PDF/CSV exports)
- Monitor ML model performance and drift
- Configure alerting rules and integrations

## 🚀 Features

### Real-time Monitoring
- **Live Event Stream**: WebSocket simulation with pause/resume controls
- **KPI Metrics**: Active attacks, packet rates, blocked IPs, model precision
- **Geographic Visualization**: Attack source heatmap
- **Time-series Charts**: Network traffic with anomaly detection overlay

### Attack Investigation
- **Attack Inspector**: Detailed view with protocol breakdown, top IPs, traffic metrics
- **ML Analysis**: Confidence scores, feature importance, flow analysis
- **Raw Data Access**: JSON event data with PCAP download simulation
- **Action Controls**: Acknowledge, mitigate, add notes, generate reports

### Advanced Features
- **Filtering & Search**: Multi-field filtering by IP, country, attack type, status, score range
- **Export Capabilities**: CSV export for filtered events
- **Report Generation**: Customizable report templates with scheduling
- **Model Management**: Version history, performance metrics, drift monitoring
- **User Management**: RBAC with admin/analyst/viewer roles

## 📁 Project Structure

```
├── App.tsx                      # Main application entry point
├── types/
│   └── index.ts                 # TypeScript type definitions
├── lib/
│   └── mock-data.ts            # Mock data generators for simulation
├── hooks/
│   └── useWebSocket.ts         # Custom hook for WebSocket simulation
├── components/
│   ├── DashboardLayout.tsx     # Main layout with sidebar and header
│   ├── KPICard.tsx             # Reusable KPI metric card
│   ├── AlertCard.tsx           # Alert display component
│   ├── LiveChart.tsx           # Time-series chart with Recharts
│   ├── GeoMap.tsx              # Geographic heatmap visualization
│   ├── AttackInspector.tsx     # Detailed attack view
│   └── ui/                     # ShadCN UI components
├── pages/
│   ├── Dashboard.tsx           # Main dashboard page
│   ├── TracesAndLogs.tsx       # Advanced filtering and search
│   ├── ModelsAndAI.tsx         # ML model monitoring
│   ├── Reports.tsx             # Report generation
│   └── Settings.tsx            # System configuration
└── styles/
    └── globals.css             # Tailwind v4 configuration
```

## 🛠️ Technology Stack

- **React 18** with TypeScript
- **Tailwind CSS v4** for styling
- **Recharts** for interactive charts
- **ShadCN UI** component library
- **Lucide React** for icons
- **Sonner** for toast notifications

## 📊 Data Flow

### Event Structure
```json
{
  "event_id": "evt_1729257896_abc123",
  "timestamp": "2025-10-18T12:34:56Z",
  "src_ip": "1.2.3.4",
  "src_asn": "AS12345",
  "src_country": "SN",
  "dst_ip": "10.0.0.5",
  "dst_port": 80,
  "protocol": "UDP",
  "packet_rate": 120000,
  "byte_rate": 15000000,
  "flow_hash": "sha256...",
  "model_score": 0.93,
  "attack_type": "UDP_flood",
  "status": "new",
  "meta": {
    "pcap_url": "/pcap/1729257896.pcap",
    "notes": ""
  }
}
```

### Attack Types Supported
- UDP Flood
- SYN Flood
- HTTP Flooding
- DNS Amplification
- ICMP Flood
- NTP Amplification

### Alert Statuses
- **new**: Newly detected attack
- **acknowledged**: SOC analyst has reviewed
- **mitigated**: Mitigation actions applied
- **false_positive**: Marked as false alarm

## 🎨 UI Components

### Dashboard Layout
- Collapsible sidebar with navigation
- Header with live status indicator, search, notifications, user menu
- Dark mode toggle
- Responsive design

### KPI Cards
- Display key metrics with trend indicators
- Color-coded alerts (green/yellow/red)
- Click-to-drill-down functionality

### Alert Cards
- Compact and detailed views
- Status badges with color coding
- Confidence score visualization
- Quick actions (acknowledge, view details)

### Charts
- Time-series with dual Y-axis (traffic + anomaly score)
- Protocol breakdown pie charts
- Top sources bar charts
- Geographic heatmap

## 🔧 Configuration

### Mock Data Generation
The application uses simulated data for demonstration:
- Events generated every 5 seconds (configurable)
- Random attack types and sources
- Realistic packet/byte rates
- Model scores between 60-100%

### WebSocket Simulation
```typescript
const { isConnected, isPaused, events, pause, resume } = useWebSocket({
  autoConnect: true,
  eventInterval: 5000  // milliseconds
});
```

## 📈 Key Features by Page

### 1. Dashboard
- Real-time KPI metrics
- Live alert feed with pause/resume
- Network traffic chart with anomaly overlay
- Geographic attack source map
- Attack type distribution
- Top source countries

### 2. Traces & Logs
- Advanced multi-field filtering
- Search by IP, ASN, event ID
- Filter by country, attack type, status, score range
- Export filtered results to CSV
- Sortable table view
- Click to view details

### 3. Models & AI
- Model version management
- Performance metrics (accuracy, precision, recall, F1)
- Confusion matrix visualization
- Feature importance analysis
- Data drift monitoring
- Version history with rollback

### 4. Reports
- Report generator with templates
- Multiple report types (summary, detailed, incident, executive, compliance)
- Scheduled reports configuration
- Recent reports list with download
- CSV/PDF export options

### 5. Settings
- **General**: Timezone, language, theme
- **Alerting**: Threshold configuration, auto-mitigation rules
- **Data Management**: Retention policies, database maintenance
- **Integrations**: Slack, PagerDuty, Jira, webhooks
- **User Management**: RBAC, permissions

## 🎯 User Workflows

### Incident Response
1. Alert appears in live feed with toast notification
2. SOC analyst clicks to view Attack Inspector
3. Review traffic metrics, protocol breakdown, top IPs
4. Acknowledge alert
5. Apply mitigation actions
6. Add investigation notes
7. Generate incident report

### Investigation
1. Navigate to Traces & Logs
2. Apply filters (IP range, country, time period)
3. Search for specific events
4. Click event to view details
5. Export filtered data to CSV

### Reporting
1. Navigate to Reports
2. Select report template
3. Configure time range and parameters
4. Generate PDF or export CSV
5. Schedule recurring reports

## 🔐 Security Features

- **RBAC**: Role-based access control (admin/analyst/viewer)
- **Audit Trail**: All actions logged
- **Data Masking**: IP masking for restricted users
- **Session Management**: JWT token simulation
- **Input Validation**: Client-side validation

## 📱 Responsive Design

- Desktop optimized (1440px)
- Tablet support
- Mobile friendly tables with horizontal scroll
- Collapsible sidebar for smaller screens

## 🚦 Getting Started

The application runs immediately in development mode with:
- 20 pre-loaded historical events
- Live event generation every 5 seconds
- All features enabled
- Dark mode support

### Key Interactions
- Click any alert to view details
- Use pause/resume to control live feed
- Apply filters in Traces & Logs
- Click "Export CSV" to download data
- Navigate between pages using sidebar

## 🔄 State Management

The application uses React hooks for state management:
- `useState` for local component state
- `useEffect` for side effects and data updates
- `useMemo` for filtered data performance
- Custom `useWebSocket` hook for real-time simulation

## 📊 Performance Optimizations

- Virtualized lists for large datasets (up to 200 events)
- Memoized filtered data
- Debounced search inputs
- Lazy chart rendering
- Event deduplication
- Automatic old event cleanup

## 🎨 Design System

Colors follow the Tailwind v4 theme:
- **Primary**: Deep blue for actions and highlights
- **Chart Colors**: 5-color palette for data visualization
- **Alert Colors**: Red (critical), Orange (high), Yellow (medium)
- **Status Colors**: Green (mitigated), Yellow (acknowledged), Red (new)

## 📝 Next Steps & Extensions

### Backend Integration
To connect to a real backend:
1. Replace `useWebSocket` hook with actual WebSocket connection
2. Update `lib/mock-data.ts` with API calls
3. Add authentication with JWT tokens
4. Implement server-side PDF generation
5. Add real PCAP download functionality

### Production Enhancements
- Add Sentry for error tracking
- Implement real-time metrics aggregation
- Add Redis for WebSocket scaling
- Implement rate limiting
- Add comprehensive E2E tests
- Set up CI/CD pipeline

### Feature Additions
- Map integration with Mapbox/Leaflet
- Packet capture replay
- Custom dashboard widgets
- Advanced ML model visualization
- Integration with SIEM systems
- Mobile application

## 🤝 Contributing

This is a demonstration application. For production use:
1. Implement real API endpoints
2. Add comprehensive testing
3. Set up proper authentication
4. Configure production build optimization
5. Add monitoring and logging

## 📄 License

This project is provided as-is for demonstration purposes.

---

**Built for SOC Engineers, Network Administrators, and Security Teams**
