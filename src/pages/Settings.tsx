import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Switch } from '../components/ui/switch';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Badge } from '../components/ui/badge';
import { 
  Settings as SettingsIcon, 
  Bell, 
  Database, 
  Users, 
  Zap,
  Save,
  Trash2
} from 'lucide-react';
import { toast } from 'sonner';

export function Settings() {
  const [emailNotifications, setEmailNotifications] = useState(true);
  const [slackNotifications, setSlackNotifications] = useState(false);
  const [autoMitigation, setAutoMitigation] = useState(false);
  const [dataRetention, setDataRetention] = useState('90');

  const handleSave = () => {
    toast.success('Settings saved successfully');
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h2 className="m-0">Settings</h2>
        <p className="text-muted-foreground m-0">Configure system preferences and integrations</p>
      </div>

      <Tabs defaultValue="general" className="w-full">
        <TabsList>
          <TabsTrigger value="general">
            <SettingsIcon className="w-4 h-4 mr-2" />
            General
          </TabsTrigger>
          <TabsTrigger value="alerts">
            <Bell className="w-4 h-4 mr-2" />
            Alerting
          </TabsTrigger>
          <TabsTrigger value="data">
            <Database className="w-4 h-4 mr-2" />
            Data Management
          </TabsTrigger>
          <TabsTrigger value="integrations">
            <Zap className="w-4 h-4 mr-2" />
            Integrations
          </TabsTrigger>
          <TabsTrigger value="users">
            <Users className="w-4 h-4 mr-2" />
            Users
          </TabsTrigger>
        </TabsList>

        <TabsContent value="general" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>System Configuration</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="timezone">Timezone</Label>
                <Select defaultValue="utc">
                  <SelectTrigger className="mt-2">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="utc">UTC</SelectItem>
                    <SelectItem value="est">Eastern Time (EST)</SelectItem>
                    <SelectItem value="pst">Pacific Time (PST)</SelectItem>
                    <SelectItem value="cet">Central European Time (CET)</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div>
                <Label htmlFor="language">Language</Label>
                <Select defaultValue="en">
                  <SelectTrigger className="mt-2">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="en">English</SelectItem>
                    <SelectItem value="fr">Français</SelectItem>
                    <SelectItem value="es">Español</SelectItem>
                    <SelectItem value="de">Deutsch</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>Dark Mode</Label>
                  <p className="text-muted-foreground m-0">Enable dark theme</p>
                </div>
                <Switch />
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>High Contrast Mode</Label>
                  <p className="text-muted-foreground m-0">Improve visibility</p>
                </div>
                <Switch />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="alerts" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Alert Rules</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="threshold">Alert Threshold (Score)</Label>
                <Input
                  id="threshold"
                  type="number"
                  placeholder="0-100"
                  defaultValue="75"
                  className="mt-2"
                />
              </div>

              <div>
                <Label htmlFor="rateLimit">Rate Limit (packets/sec)</Label>
                <Input
                  id="rateLimit"
                  type="number"
                  placeholder="packets per second"
                  defaultValue="100000"
                  className="mt-2"
                />
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>Auto-acknowledge Low Priority</Label>
                  <p className="text-muted-foreground m-0">Automatically acknowledge alerts with score &lt; 60</p>
                </div>
                <Switch />
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>Auto-mitigation</Label>
                  <p className="text-muted-foreground m-0">Automatically mitigate critical attacks (score &gt; 95)</p>
                </div>
                <Switch 
                  checked={autoMitigation}
                  onCheckedChange={setAutoMitigation}
                />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Notification Channels</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <Label>Email Notifications</Label>
                  <p className="text-muted-foreground m-0">Receive alerts via email</p>
                </div>
                <Switch 
                  checked={emailNotifications}
                  onCheckedChange={setEmailNotifications}
                />
              </div>

              {emailNotifications && (
                <div>
                  <Label htmlFor="email">Email Address</Label>
                  <Input
                    id="email"
                    type="email"
                    placeholder="soc@company.com"
                    defaultValue="soc@company.com"
                    className="mt-2"
                  />
                </div>
              )}

              <div className="flex items-center justify-between">
                <div>
                  <Label>Slack Notifications</Label>
                  <p className="text-muted-foreground m-0">Send alerts to Slack channel</p>
                </div>
                <Switch 
                  checked={slackNotifications}
                  onCheckedChange={setSlackNotifications}
                />
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>PagerDuty Integration</Label>
                  <p className="text-muted-foreground m-0">Create incidents in PagerDuty</p>
                </div>
                <Switch />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="data" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Data Retention</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="retention">Retention Period (days)</Label>
                <Select value={dataRetention} onValueChange={setDataRetention}>
                  <SelectTrigger className="mt-2">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="30">30 days</SelectItem>
                    <SelectItem value="60">60 days</SelectItem>
                    <SelectItem value="90">90 days</SelectItem>
                    <SelectItem value="180">180 days</SelectItem>
                    <SelectItem value="365">1 year</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="p-4 bg-muted rounded-lg">
                <p className="m-0">
                  Events older than {dataRetention} days will be automatically archived or deleted based on your configuration.
                </p>
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <Label>Archive to Cold Storage</Label>
                  <p className="text-muted-foreground m-0">Move old events to archive instead of deletion</p>
                </div>
                <Switch defaultChecked />
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Database Maintenance</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="flex items-center justify-between">
                <div>
                  <p className="m-0">Total Events Stored</p>
                  <p className="text-muted-foreground m-0">Last 90 days</p>
                </div>
                <Badge variant="outline">245,892</Badge>
              </div>

              <div className="flex items-center justify-between">
                <div>
                  <p className="m-0">Database Size</p>
                  <p className="text-muted-foreground m-0">Current usage</p>
                </div>
                <Badge variant="outline">12.4 GB</Badge>
              </div>

              <Button variant="destructive" className="w-full mt-4">
                <Trash2 className="w-4 h-4 mr-2" />
                Purge Old Data
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="integrations" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>External Integrations</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {[
                { name: 'Slack', status: 'connected', icon: '💬' },
                { name: 'PagerDuty', status: 'disconnected', icon: '📟' },
                { name: 'Jira', status: 'disconnected', icon: '📊' },
                { name: 'Webhook', status: 'connected', icon: '🔗' }
              ].map((integration) => (
                <div
                  key={integration.name}
                  className="flex items-center justify-between p-4 border border-border rounded-lg"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">{integration.icon}</span>
                    <div>
                      <h4 className="m-0">{integration.name}</h4>
                      <Badge 
                        variant={integration.status === 'connected' ? 'default' : 'outline'}
                        className={integration.status === 'connected' ? 'bg-green-500' : ''}
                      >
                        {integration.status}
                      </Badge>
                    </div>
                  </div>
                  <Button variant="outline" size="sm">
                    {integration.status === 'connected' ? 'Configure' : 'Connect'}
                  </Button>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>API Configuration</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="apiKey">API Key</Label>
                <div className="flex gap-2 mt-2">
                  <Input
                    id="apiKey"
                    type="password"
                    value="••••••••••••••••••••"
                    readOnly
                  />
                  <Button variant="outline">Regenerate</Button>
                </div>
              </div>

              <div>
                <Label htmlFor="webhookUrl">Webhook URL</Label>
                <Input
                  id="webhookUrl"
                  placeholder="https://your-endpoint.com/webhook"
                  className="mt-2"
                />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="users" className="space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>User Management</CardTitle>
              <Button size="sm">
                <Users className="w-4 h-4 mr-2" />
                Add User
              </Button>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {[
                  { name: 'John Doe', email: 'john@company.com', role: 'admin' },
                  { name: 'Jane Smith', email: 'jane@company.com', role: 'analyst' },
                  { name: 'Bob Wilson', email: 'bob@company.com', role: 'analyst' },
                  { name: 'Alice Brown', email: 'alice@company.com', role: 'viewer' }
                ].map((user) => (
                  <div
                    key={user.email}
                    className="flex items-center justify-between p-4 border border-border rounded-lg"
                  >
                    <div>
                      <h4 className="m-0">{user.name}</h4>
                      <p className="text-muted-foreground m-0">{user.email}</p>
                    </div>
                    <div className="flex items-center gap-3">
                      <Badge variant={user.role === 'admin' ? 'default' : 'outline'}>
                        {user.role}
                      </Badge>
                      <Button variant="outline" size="sm">Edit</Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Role Permissions</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {[
                  { role: 'Admin', permissions: ['Full access', 'User management', 'System config'] },
                  { role: 'Analyst', permissions: ['View alerts', 'Acknowledge', 'Mitigate', 'Export reports'] },
                  { role: 'Viewer', permissions: ['View alerts', 'View reports'] }
                ].map((role) => (
                  <div key={role.role} className="p-4 border border-border rounded-lg">
                    <h4 className="m-0 mb-2">{role.role}</h4>
                    <div className="flex flex-wrap gap-2">
                      {role.permissions.map((permission) => (
                        <Badge key={permission} variant="outline">
                          {permission}
                        </Badge>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Save Button */}
      <div className="flex justify-end">
        <Button onClick={handleSave} size="lg">
          <Save className="w-4 h-4 mr-2" />
          Save Settings
        </Button>
      </div>
    </div>
  );
}
