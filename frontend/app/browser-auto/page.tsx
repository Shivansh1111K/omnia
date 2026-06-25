'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Globe,
  Play,
  Pause,
  Square,
  Plus,
  Trash2,
  Settings,
  Clock,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  MousePointer,
  Type,
  Upload,
  Download,
  Eye,
  Bot,
  Sparkles,
  Zap,
  ChevronRight,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';

interface BrowserSession {
  id: string;
  name: string;
  url: string;
  status: 'running' | 'paused' | 'completed' | 'failed';
  progress: number;
  steps: number;
  completedSteps: number;
  startTime: string;
  duration: string;
}

const sessions: BrowserSession[] = [
  {
    id: '1',
    name: 'Auto-login to Dashboard',
    url: 'https://analytics.company.com',
    status: 'running',
    progress: 65,
    steps: 5,
    completedSteps: 3,
    startTime: '2 min ago',
    duration: '3m 24s',
  },
  {
    id: '2',
    name: 'Data Extraction - Competitors',
    url: 'https://competitor-analysis.com',
    status: 'completed',
    progress: 100,
    steps: 8,
    completedSteps: 8,
    startTime: '15 min ago',
    duration: '12m 45s',
  },
  {
    id: '3',
    name: 'Form Filling - Tax Returns',
    url: 'https://tax-portal.gov',
    status: 'failed',
    progress: 40,
    steps: 10,
    completedSteps: 4,
    startTime: '30 min ago',
    duration: '8m 12s',
  },
  {
    id: '4',
    name: 'File Download - Reports',
    url: 'https://reports.company.com',
    status: 'paused',
    progress: 75,
    steps: 4,
    completedSteps: 3,
    startTime: '1 hour ago',
    duration: '5m 30s',
  },
];

const workflowTemplates = [
  { id: '1', name: 'Auto Login & Data Extract', icon: Eye, description: 'Login to any website and extract structured data' },
  { id: '2', name: 'Form Automation', icon: Type, description: 'Automatically fill and submit web forms' },
  { id: '3', name: 'File Upload/Download', icon: Upload, description: 'Automate file transfers on web portals' },
  { id: '4', name: 'Multi-step Workflow', icon: ChevronRight, description: 'Chain multiple browser actions together' },
];

const statusConfig = {
  running: { icon: RefreshCw, color: 'text-blue-400', bg: 'bg-blue-500/10', label: 'Running' },
  paused: { icon: Pause, color: 'text-yellow-400', bg: 'bg-yellow-500/10', label: 'Paused' },
  completed: { icon: CheckCircle2, color: 'text-green-400', bg: 'bg-green-500/10', label: 'Completed' },
  failed: { icon: AlertCircle, color: 'text-red-400', bg: 'bg-red-500/10', label: 'Failed' },
};

export default function BrowserPage() {
  const [activeTab, setActiveTab] = useState('sessions');

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Browser Automation</h1>
          <p className="text-muted-foreground mt-1">Automate web browsing and data extraction</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Plus className="h-4 w-4" />
          New Session
        </Button>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="bg-card border">
          <TabsTrigger value="sessions">Active Sessions</TabsTrigger>
          <TabsTrigger value="workflows">Workflows</TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
        </TabsList>
      </Tabs>

      {activeTab === 'sessions' && (
        <div className="space-y-4">
          {sessions.map((session, index) => {
            const status = statusConfig[session.status];
            const StatusIcon = status.icon;

            return (
              <motion.div
                key={session.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <Card className="bg-card/50 border-border/50">
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-center gap-3">
                        <div className={cn('w-10 h-10 rounded-lg flex items-center justify-center', status.bg)}>
                          <StatusIcon className={cn('h-5 w-5', status.color)} />
                        </div>
                        <div>
                          <h3 className="font-semibold text-sm">{session.name}</h3>
                          <p className="text-xs text-muted-foreground">{session.url}</p>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge variant="outline" className={cn('text-[10px]', status.color)}>
                          {status.label}
                        </Badge>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <Settings className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon" className="h-8 w-8 text-destructive">
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>

                    <div className="space-y-2">
                      <div className="flex items-center justify-between text-xs">
                        <span className="text-muted-foreground">Progress</span>
                        <span className="font-medium">{session.completedSteps}/{session.steps} steps</span>
                      </div>
                      <Progress value={session.progress} className="h-2" />
                    </div>

                    <div className="flex items-center gap-4 mt-4 text-xs text-muted-foreground">
                      <div className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        Started {session.startTime}
                      </div>
                      <div className="flex items-center gap-1">
                        <Zap className="h-3 w-3" />
                        Duration: {session.duration}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            );
          })}
        </div>
      )}

      {activeTab === 'workflows' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {workflowTemplates.map((template, index) => {
            const Icon = template.icon;
            return (
              <motion.div
                key={template.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <Card className="bg-card/50 border-border/50 hover:border-omnia-500/20 transition-colors cursor-pointer group">
                  <CardContent className="p-5">
                    <div className="flex items-start gap-4">
                      <div className="w-12 h-12 rounded-xl bg-omnia-500/10 flex items-center justify-center group-hover:bg-omnia-500/20 transition-colors">
                        <Icon className="h-6 w-6 text-omnia-400" />
                      </div>
                      <div className="flex-1">
                        <h3 className="font-semibold">{template.name}</h3>
                        <p className="text-xs text-muted-foreground mt-1">{template.description}</p>
                        <Button variant="outline" size="sm" className="mt-3 text-xs">
                          Use Template
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            );
          })}
        </div>
      )}

      {activeTab === 'history' && (
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-6">
            <div className="text-center py-12 text-muted-foreground">
              <Globe className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <p>Session history will appear here</p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
