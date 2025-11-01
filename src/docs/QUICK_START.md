# DDoS Shield - Quick Start Guide

## 🚀 Immediate Use

The application is ready to run immediately with:
- ✅ Pre-loaded sample events
- ✅ Live event simulation
- ✅ All features enabled
- ✅ No configuration required

## 📍 Navigation Guide

### Main Dashboard
**Location**: Default landing page

**What you'll see**:
- 5 KPI cards showing real-time metrics
- Live alerts feed (updates every 5 seconds)
- Network traffic chart with anomaly detection
- Geographic heatmap of attack sources
- Attack type distribution
- Top source countries

**Key Actions**:
- Click "Pause Feed" to stop live updates
- Click "Resume Feed" to restart
- Click "Acknowledge All" to mark all new alerts as reviewed
- Click any alert card to view detailed investigation

### Attack Inspector
**How to access**: Click any alert from Dashboard or Traces & Logs

**Features**:
- Overview tab: Protocol distribution, top source IPs, traffic metrics
- Analysis tab: ML model confidence, flow hash, classification details
- Raw Data tab: JSON payload with PCAP download option
- Actions tab: Acknowledge, mitigate, add notes, generate report

### Traces & Logs
**Location**: Click "Traces & Logs" in sidebar

**Features**:
- Search by IP, ASN, event ID
- Multi-field filtering (country, attack type, status, timeframe)
- Sortable table with all events
- Export filtered results to CSV
- Click any row to view Attack Inspector

**Try this**:
1. Enter an IP address in the "Filter by IP" field
2. Select a country from the dropdown
3. Set attack type to "UDP Flood"
4. Click "Export CSV" to download filtered data

### Models & AI
**Location**: Click "Models & AI" in sidebar

**What you'll see**:
- Current model version and status
- Performance metrics (accuracy, precision, recall, F1 score)
- Confusion matrix visualization
- Feature importance chart
- Data drift monitoring
- Model version history

**Key Actions**:
- Click "Retrain Model" to simulate model retraining
- Click "Rollback" to revert to previous version
- Click "Restore" on archived versions

### Reports
**Location**: Click "Reports" in sidebar

**Features**:
- Report generator with templates
- Scheduled reports configuration
- Recent reports list

**Try this**:
1. Enter a report name (e.g., "Weekly Summary")
2. Select report type (Summary, Detailed, Incident, etc.)
3. Choose time range
4. Click "Generate PDF" or "Export CSV"

### Settings
**Location**: Click "Settings" in sidebar

**Tabs**:
- **General**: Timezone, language, theme preferences
- **Alerting**: Configure alert thresholds, auto-mitigation rules
- **Data Management**: Set retention policies, database maintenance
- **Integrations**: Connect Slack, PagerDuty, webhooks
- **Users**: Manage team members and permissions

## 🎯 Common Workflows

### 1. Responding to a Critical Alert

```
1. Alert appears with red badge (score > 85)
2. Toast notification shows in top-right
3. Click alert or "View" in toast
4. Review Attack Inspector details
5. Check protocol breakdown and top IPs
6. Click "Acknowledge Alert"
7. Click "Mitigate Attack" if confirmed
8. Add investigation notes
9. Click "Generate Report"
```

### 2. Investigating Historical Events

```
1. Navigate to "Traces & Logs"
2. Set time range to "Last 24 hours"
3. Filter by attack type or country
4. Click event to view details
5. Export filtered data to CSV
```

### 3. Generating a Weekly Report

```
1. Navigate to "Reports"
2. Click "Weekly Security Summary" template
3. Or create custom report:
   - Name: "Weekly Summary - Oct 18"
   - Type: Summary Report
   - Time Range: Last 7 Days
4. Click "Generate PDF"
5. Report appears in "Recent Reports" section
```

### 4. Monitoring Model Performance

```
1. Navigate to "Models & AI"
2. Check current accuracy (should be > 95%)
3. Review confusion matrix for false positives/negatives
4. Monitor drift metrics (should be < 0.2)
5. If drift is high, click "Retrain Model"
```

## 🎨 UI Features

### Dark Mode
- Click moon/sun icon in header to toggle
- Persists across sessions

### Search
- Global search in header searches across:
  - IP addresses
  - ASN numbers
  - Event IDs
  - Attack types

### Notifications
- Bell icon shows unread notifications
- Click to view notification center

### User Menu
- Click user icon in header
- Access profile, settings, logout

## ⚡ Keyboard Shortcuts (Planned)

- `Ctrl/Cmd + K`: Open global search
- `Ctrl/Cmd + /`: Toggle sidebar
- `Esc`: Close modals/dialogs
- `A`: Acknowledge selected alert
- `M`: Mitigate selected attack

## 📊 Understanding the Data

### Alert Severity (Color Coding)
- **Red (90-100)**: Critical - Immediate action required
- **Orange (75-89)**: High - Investigation needed
- **Yellow (60-74)**: Medium - Monitor closely

### Alert Status
- **New** (red badge): Requires attention
- **Acknowledged** (yellow badge): Under investigation
- **Mitigated** (green badge): Actions taken
- **False Positive** (gray badge): Dismissed

### Attack Types
- **UDP Flood**: High-volume UDP traffic
- **SYN Flood**: TCP SYN packets without completion
- **HTTP Flooding**: Application layer attacks
- **DNS Amplification**: Reflected DNS queries
- **ICMP Flood**: Ping flood attacks
- **NTP Amplification**: NTP reflection attacks

## 🔧 Customization

### Adjusting Event Rate
Edit `/hooks/useWebSocket.ts`:
```typescript
eventInterval: 5000  // Change to desired milliseconds
```

### Changing Initial Events
Edit `/lib/mock-data.ts`:
```typescript
generateInitialEvents(20)  // Change number of events
```

### Adding Custom Attack Types
Edit `/types/index.ts`:
```typescript
export type AttackType = 
  | 'UDP_flood' 
  | 'SYN_flood'
  | 'your_custom_type';  // Add here
```

## 🐛 Troubleshooting

### Events Not Appearing
- Check if live feed is paused (click Resume)
- Verify browser console for errors

### Charts Not Rendering
- Ensure browser supports SVG
- Check window size (charts need minimum width)

### Export Not Working
- Check browser popup blockers
- Verify download permissions

### Notifications Not Showing
- Check toast notifications aren't blocked
- Ensure Sonner component is mounted

## 📱 Mobile/Tablet Usage

The dashboard is responsive but optimized for desktop:
- Sidebar auto-collapses on mobile
- Tables scroll horizontally
- Charts adapt to screen size
- Touch-friendly buttons and controls

## 🔐 Demo Credentials

This is a frontend-only demo, no authentication is required.

For production:
- Username: `analyst@company.com`
- Password: `demo_password`
- Role: Analyst (view, acknowledge, mitigate)

## 📈 Performance Tips

1. **Pause live feed** when not actively monitoring
2. **Use filters** in Traces & Logs to reduce data
3. **Clear old events** using "Clear Events" button
4. **Export large datasets** to CSV instead of viewing in table

## 🎓 Learning Resources

### Understanding DDoS Attacks
- [OWASP DDoS Guide](https://owasp.org)
- [Cloudflare Learning Center](https://www.cloudflare.com/learning/ddos)

### Network Security Operations
- SOC Analyst training materials
- SIEM integration best practices
- Incident response playbooks

## 🚀 Next Steps

Once familiar with the UI:
1. Review the full README.md for technical details
2. Check `/docs/api-payload-examples.json` for API integration
3. Explore the codebase structure
4. Consider backend integration for production use

## 💡 Pro Tips

- **Pin important filters**: Save frequently used filter combinations
- **Schedule reports**: Automate weekly/monthly reports
- **Monitor model drift**: Check AI page weekly
- **Use tags**: Add custom tags to events for categorization
- **Export regularly**: Backup important incident data
- **Review false positives**: Help improve model accuracy

## 📞 Support

For questions or issues:
- Check the README.md for detailed documentation
- Review code comments for implementation details
- Examine mock data generators to understand data flow

---

**Happy Monitoring! 🛡️**
