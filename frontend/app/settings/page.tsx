'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Settings,
  User,
  Bell,
  Shield,
  Palette,
  Globe,
  Key,
  Save,
  Bot,
  Sparkles,
  Mail,
  Moon,
  Sun,
  Monitor,
  Smartphone,
  Laptop,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Switch } from '@/components/ui/switch';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Separator } from '@/components/ui/separator';
import { cn } from '@/lib/utils';
import { useAppStore } from '@/lib/store';

export default function SettingsPage() {
  const { theme, toggleTheme } = useAppStore();
  const [activeTab, setActiveTab] = useState('profile');

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Settings</h1>
        <p className="text-muted-foreground mt-1">Manage your account and preferences</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar */}
        <Card className="bg-card/50 border-border/50 lg:col-span-1 h-fit">
          <CardContent className="p-4">
            <div className="space-y-1">
              {[
                { id: 'profile', label: 'Profile', icon: User },
                { id: 'notifications', label: 'Notifications', icon: Bell },
                { id: 'security', label: 'Security', icon: Shield },
                { id: 'appearance', label: 'Appearance', icon: Palette },
                { id: 'integrations', label: 'Integrations', icon: Globe },
                { id: 'agents', label: 'Agent Settings', icon: Bot },
              ].map((item) => (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={cn(
                    'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors',
                    activeTab === item.id
                      ? 'bg-omnia-500/15 text-omnia-400'
                      : 'text-muted-foreground hover:text-foreground hover:bg-accent/50'
                  )}
                >
                  <item.icon className="h-4 w-4" />
                  {item.label}
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Content */}
        <div className="lg:col-span-3 space-y-6">
          {activeTab === 'profile' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="bg-card/50 border-border/50">
                <CardHeader>
                  <CardTitle>Profile Settings</CardTitle>
                  <CardDescription>Manage your personal information</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="flex items-center gap-4">
                    <Avatar className="h-20 w-20">
                      <AvatarFallback className="bg-omnia-500/20 text-omnia-400 text-2xl">U</AvatarFallback>
                    </Avatar>
                    <div>
                      <Button variant="outline" size="sm">Change Avatar</Button>
                      <p className="text-xs text-muted-foreground mt-2">JPG, PNG or GIF. Max 2MB.</p>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Full Name</label>
                      <Input defaultValue="User Name" />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Email</label>
                      <Input defaultValue="user@omnia.ai" />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Job Title</label>
                      <Input defaultValue="Product Manager" />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Company</label>
                      <Input defaultValue="omnia AI Inc." />
                    </div>
                  </div>

                  <Button variant="omnia" className="gap-2">
                    <Save className="h-4 w-4" />
                    Save Changes
                  </Button>
                </CardContent>
              </Card>
            </motion.div>
          )}

          {activeTab === 'appearance' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="bg-card/50 border-border/50">
                <CardHeader>
                  <CardTitle>Appearance</CardTitle>
                  <CardDescription>Customize the look and feel of omnia</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      {theme === 'dark' ? <Moon className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
                      <div>
                        <p className="text-sm font-medium">Theme</p>
                        <p className="text-xs text-muted-foreground">Toggle between light and dark mode</p>
                      </div>
                    </div>
                    <Switch checked={theme === 'dark'} onCheckedChange={toggleTheme} />
                  </div>

                  <Separator />

                  <div className="space-y-3">
                    <p className="text-sm font-medium">Accent Color</p>
                    <div className="flex gap-3">
                      {['omnia', 'blue', 'purple', 'orange', 'pink'].map((color) => (
                        <button
                          key={color}
                          className={cn(
                            'w-8 h-8 rounded-full border-2 transition-all',
                            color === 'omnia' ? 'bg-omnia-500 border-omnia-300' :
                            color === 'blue' ? 'bg-blue-500 border-blue-300' :
                            color === 'purple' ? 'bg-purple-500 border-purple-300' :
                            color === 'orange' ? 'bg-orange-500 border-orange-300' :
                            'bg-pink-500 border-pink-300'
                          )}
                        />
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          )}

          {activeTab === 'agents' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="bg-card/50 border-border/50">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Bot className="h-5 w-5 text-omnia-400" />
                    Agent Configuration
                  </CardTitle>
                  <CardDescription>Configure AI agent behavior and permissions</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="p-4 rounded-lg bg-omnia-500/5 border border-omnia-500/10">
                    <div className="flex items-center gap-2 mb-2">
                      <Key className="h-4 w-4 text-omnia-400" />
                      <span className="text-sm font-medium">API Configuration</span>
                    </div>
                    <p className="text-xs text-muted-foreground mb-3">
                      Configure your Google Gemini API key for AI processing.
                    </p>
                    <Input
                      type="password"
                      placeholder="Enter your Gemini API key"
                      defaultValue="AIza..."
                      className="text-sm"
                    />
                    <p className="text-[10px] text-muted-foreground mt-1">
                      Get your free API key from Google AI Studio
                    </p>
                  </div>

                  <div className="space-y-4">
                    {[
                      { label: 'Auto-execute tasks', desc: 'Allow agents to execute tasks without confirmation', defaultChecked: true },
                      { label: 'Email access', desc: 'Allow agents to read and send emails', defaultChecked: true },
                      { label: 'Calendar access', desc: 'Allow agents to manage your calendar', defaultChecked: true },
                      { label: 'Browser automation', desc: 'Allow agents to control browser sessions', defaultChecked: false },
                      { label: 'Background execution', desc: 'Allow agents to work when app is closed', defaultChecked: true },
                    ].map((setting) => (
                      <div key={setting.label} className="flex items-center justify-between">
                        <div>
                          <p className="text-sm font-medium">{setting.label}</p>
                          <p className="text-xs text-muted-foreground">{setting.desc}</p>
                        </div>
                        <Switch defaultChecked={setting.defaultChecked} />
                      </div>
                    ))}
                  </div>

                  <Button variant="omnia" className="gap-2">
                    <Save className="h-4 w-4" />
                    Save Agent Settings
                  </Button>
                </CardContent>
              </Card>
            </motion.div>
          )}

          {activeTab === 'notifications' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="bg-card/50 border-border/50">
                <CardHeader>
                  <CardTitle>Notifications</CardTitle>
                  <CardDescription>Choose what you want to be notified about</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {[
                    { label: 'Task completions', desc: 'Get notified when agents complete tasks' },
                    { label: 'New emails', desc: 'Get notified about important emails' },
                    { label: 'Meeting reminders', desc: 'Get reminded before meetings' },
                    { label: 'Agent errors', desc: 'Get notified when agents encounter errors' },
                    { label: 'Daily summary', desc: 'Receive a daily summary of agent activity' },
                  ].map((setting) => (
                    <div key={setting.label} className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium">{setting.label}</p>
                        <p className="text-xs text-muted-foreground">{setting.desc}</p>
                      </div>
                      <Switch defaultChecked />
                    </div>
                  ))}
                </CardContent>
              </Card>
            </motion.div>
          )}

          {activeTab === 'security' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="bg-card/50 border-border/50">
                <CardHeader>
                  <CardTitle>Security</CardTitle>
                  <CardDescription>Manage your security settings</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Current Password</label>
                    <Input type="password" placeholder="Enter current password" />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">New Password</label>
                    <Input type="password" placeholder="Enter new password" />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Confirm Password</label>
                    <Input type="password" placeholder="Confirm new password" />
                  </div>
                  <Button variant="omnia">Update Password</Button>
                </CardContent>
              </Card>
            </motion.div>
          )}

          {activeTab === 'integrations' && (
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
              <Card className="bg-card/50 border-border/50">
                <CardHeader>
                  <CardTitle>Integrations</CardTitle>
                  <CardDescription>Connect omnia with your favorite tools</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    {[
                      { name: 'Google Workspace', desc: 'Gmail, Calendar, Drive integration', connected: true },
                      { name: 'Slack', desc: 'Send notifications and commands to Slack', connected: true },
                      { name: 'GitHub', desc: 'Code review and repository management', connected: false },
                      { name: 'Notion', desc: 'Document and knowledge base sync', connected: false },
                      { name: 'Zapier', desc: 'Connect with 5000+ apps', connected: false },
                    ].map((integration) => (
                      <div key={integration.name} className="flex items-center justify-between p-4 rounded-lg bg-accent/30">
                        <div>
                          <p className="text-sm font-medium">{integration.name}</p>
                          <p className="text-xs text-muted-foreground">{integration.desc}</p>
                        </div>
                        <Badge variant={integration.connected ? 'success' : 'secondary'} className="text-[10px]">
                          {integration.connected ? 'Connected' : 'Not Connected'}
                        </Badge>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          )}
        </div>
      </div>
    </div>
  );
}
