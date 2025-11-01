import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { Badge } from '../components/ui/badge';
import { FileText, Download, Calendar, Clock, Plus } from 'lucide-react';
import { toast } from 'sonner';

export function Reports() {
  const [reportName, setReportName] = useState('');
  const [reportType, setReportType] = useState('summary');
  const [timeRange, setTimeRange] = useState('24h');

  const handleGenerateReport = () => {
    if (!reportName) {
      toast.error('Please enter a report name');
      return;
    }

    // Simulate PDF generation
    toast.success('Report generation started. Download will begin shortly.');
    
    // Reset form
    setTimeout(() => {
      setReportName('');
      toast.success('Report generated successfully');
    }, 2000);
  };

  const existingReports = [
    {
      id: 1,
      name: 'Weekly Security Summary',
      type: 'Summary Report',
      date: '2025-10-18 14:30',
      size: '2.4 MB',
      status: 'completed'
    },
    {
      id: 2,
      name: 'Incident Report - Attack #8821',
      type: 'Incident Report',
      date: '2025-10-17 09:15',
      size: '1.8 MB',
      status: 'completed'
    },
    {
      id: 3,
      name: 'Monthly Analysis October',
      type: 'Analysis Report',
      date: '2025-10-15 16:45',
      size: '5.2 MB',
      status: 'completed'
    },
    {
      id: 4,
      name: 'Executive Summary Q4',
      type: 'Executive Report',
      date: '2025-10-12 11:20',
      size: '3.1 MB',
      status: 'completed'
    }
  ];

  const scheduledReports = [
    {
      id: 1,
      name: 'Daily Security Digest',
      schedule: 'Daily at 08:00',
      nextRun: '2025-10-19 08:00',
      enabled: true
    },
    {
      id: 2,
      name: 'Weekly SOC Summary',
      schedule: 'Monday at 09:00',
      nextRun: '2025-10-21 09:00',
      enabled: true
    },
    {
      id: 3,
      name: 'Monthly Executive Report',
      schedule: '1st of month at 10:00',
      nextRun: '2025-11-01 10:00',
      enabled: false
    }
  ];

  return (
    <div className="p-6 space-y-6">
      <div>
        <h2 className="m-0">Reports</h2>
        <p className="text-muted-foreground m-0">Generate and manage security reports</p>
      </div>

      <div className="grid grid-cols-2 gap-6">
        {/* Report Generator */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="w-5 h-5" />
              Generate New Report
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label htmlFor="reportName">Report Name</Label>
              <Input
                id="reportName"
                placeholder="e.g., Weekly Security Summary"
                value={reportName}
                onChange={(e) => setReportName(e.target.value)}
                className="mt-2"
              />
            </div>

            <div>
              <Label htmlFor="reportType">Report Type</Label>
              <Select value={reportType} onValueChange={setReportType}>
                <SelectTrigger className="mt-2">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="summary">Summary Report</SelectItem>
                  <SelectItem value="detailed">Detailed Analysis</SelectItem>
                  <SelectItem value="incident">Incident Report</SelectItem>
                  <SelectItem value="executive">Executive Summary</SelectItem>
                  <SelectItem value="compliance">Compliance Report</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div>
              <Label htmlFor="timeRange">Time Range</Label>
              <Select value={timeRange} onValueChange={setTimeRange}>
                <SelectTrigger className="mt-2">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="1h">Last Hour</SelectItem>
                  <SelectItem value="24h">Last 24 Hours</SelectItem>
                  <SelectItem value="7d">Last 7 Days</SelectItem>
                  <SelectItem value="30d">Last 30 Days</SelectItem>
                  <SelectItem value="custom">Custom Range</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div>
              <Label htmlFor="description">Description (Optional)</Label>
              <Textarea
                id="description"
                placeholder="Add notes about this report..."
                rows={3}
                className="mt-2"
              />
            </div>

            <div className="flex gap-3 pt-4">
              <Button onClick={handleGenerateReport} className="flex-1">
                <FileText className="w-4 h-4 mr-2" />
                Generate PDF
              </Button>
              <Button variant="outline" className="flex-1">
                <Download className="w-4 h-4 mr-2" />
                Export CSV
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Report Templates */}
        <Card>
          <CardHeader>
            <CardTitle>Report Templates</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {[
              {
                name: 'Executive Summary',
                description: 'High-level overview for executives',
                icon: '📊'
              },
              {
                name: 'Technical Analysis',
                description: 'Detailed technical breakdown',
                icon: '🔧'
              },
              {
                name: 'Incident Report',
                description: 'Specific attack investigation',
                icon: '🚨'
              },
              {
                name: 'Compliance Report',
                description: 'Regulatory compliance documentation',
                icon: '📋'
              }
            ].map((template) => (
              <div
                key={template.name}
                className="p-4 border border-border rounded-lg hover:border-primary cursor-pointer transition-colors"
              >
                <div className="flex items-start gap-3">
                  <span className="text-2xl">{template.icon}</span>
                  <div className="flex-1">
                    <h4 className="m-0">{template.name}</h4>
                    <p className="text-muted-foreground m-0">{template.description}</p>
                  </div>
                  <Button size="sm" variant="outline">Use</Button>
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      {/* Scheduled Reports */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <Clock className="w-5 h-5" />
            Scheduled Reports
          </CardTitle>
          <Button size="sm">
            <Plus className="w-4 h-4 mr-2" />
            New Schedule
          </Button>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {scheduledReports.map((report) => (
              <div
                key={report.id}
                className="flex items-center justify-between p-4 border border-border rounded-lg"
              >
                <div className="flex items-center gap-4">
                  <div className={`w-3 h-3 rounded-full ${report.enabled ? 'bg-green-500' : 'bg-gray-500'}`} />
                  <div>
                    <h4 className="m-0">{report.name}</h4>
                    <p className="text-muted-foreground m-0">{report.schedule}</p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <div className="text-right">
                    <p className="text-muted-foreground m-0">Next run</p>
                    <p className="m-0">{report.nextRun}</p>
                  </div>
                  <Button variant="outline" size="sm">Edit</Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Recent Reports */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle className="flex items-center gap-2">
            <Calendar className="w-5 h-5" />
            Recent Reports
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {existingReports.map((report) => (
              <div
                key={report.id}
                className="flex items-center justify-between p-4 border border-border rounded-lg hover:border-primary transition-colors"
              >
                <div className="flex items-center gap-4">
                  <FileText className="w-8 h-8 text-muted-foreground" />
                  <div>
                    <h4 className="m-0">{report.name}</h4>
                    <p className="text-muted-foreground m-0">
                      {report.type} · {report.date}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <div className="text-right">
                    <Badge variant="outline">{report.size}</Badge>
                    <Badge className="ml-2 bg-green-500">{report.status}</Badge>
                  </div>
                  <Button variant="outline" size="sm">
                    <Download className="w-4 h-4 mr-2" />
                    Download
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
