'use client';

import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  MessageSquare,
  CheckSquare,
  Calendar,
  Bell,
  TrendingUp,
  Activity,
  Bot,
  Zap,
  Clock,
  ArrowUpRight,
  ArrowDownRight,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { cn } from '@/components/ui/utils';

const stats = [
  { label: 'Active Tasks', value: '12', change: '+3', trend: 'up', icon: CheckSquare, color: 'text-omnia-400' },
  { label: 'AI Agents', value: '8', change: '+2', trend: 'up', icon: Bot, color: 'text-blue-400' },
  { label: 'Messages Today', value: '156', change: '+24', trend: 'up', icon: MessageSquare, color: 'text-purple-400' },
  { label: 'Meetings', value: '3', change: '-1', trend: 'down', icon: Calendar, color: 'text-orange-400' },
];

const recentTasks = [
  { id: '1', title: 'Generate Q2 Sales Report', agent: 'Analytics Agent', status: 'in_progress', priority: 'high', time: '2 min ago' },
  { id: '2', title: 'Schedule Team Meeting', agent: 'Calendar Agent', status: 'completed', priority: 'medium', time: '15 min ago' },
  { id: '3', title: 'Research Competitor Analysis', agent: 'Research Agent', status: 'pending', priority: 'high', time: '30 min ago' },
  { id: '4', title: 'Send Follow-up Emails', agent: 'Email Agent', status: 'in_progress', priority: 'low', time: '1 hour ago' },
  { id: '5', title: 'Update CRM Records', agent: 'CRM Agent', status: 'completed', priority: 'medium', time: '2 hours ago' },
];

const agentActivity = [
  { id: '1', name: 'Supervisor Agent', status: 'active', task: 'Orchestrating workflow', progress: 85 },
  { id: '2', name: 'Research Agent', status: 'busy', task: 'Analyzing market data', progress: 62 },
  { id: '3', name: 'Email Agent', status: 'active', task: 'Processing inbox', progress: 45 },
  { id: '4', name: 'Calendar Agent', status: 'idle', task: 'Waiting for commands', progress: 0 },
  { id: '5', name: 'Analytics Agent', status: 'busy', task: 'Generating reports', progress: 78 },
];

const notifications = [
  { id: '1', title: 'Task Completed', message: 'Research Agent finished market analysis', time: '2 min ago', type: 'success' },
  { id: '2', title: 'New Email', message: '3 unread emails from clients', time: '15 min ago', type: 'info' },
  { id: '3', title: 'Meeting Alert', message: 'Team standup in 30 minutes', time: '25 min ago', type: 'warning' },
  { id: '4', title: 'Agent Error', message: 'Browser Agent encountered CORS issue', time: '1 hour ago', type: 'error' },
];

const upcomingMeetings = [
  { id: '1', title: 'Product Review', time: '2:00 PM', duration: '1h', attendees: 5 },
  { id: '2', title: 'Client Call - Acme Corp', time: '4:30 PM', duration: '45m', attendees: 3 },
  { id: '3', title: 'Sprint Planning', time: 'Tomorrow 10:00 AM', duration: '2h', attendees: 8 },
];

export default function DashboardPage() {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) return null;

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-muted-foreground mt-1">Welcome back! Here&apos;s what&apos;s happening today.</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Zap className="h-4 w-4" />
          New Task
        </Button>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
          >
            <Card className="bg-card/50 border-border/50 hover:border-omnia-500/30 transition-colors">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div className="space-y-2">
                    <p className="text-sm text-muted-foreground">{stat.label}</p>
                    <p className="text-3xl font-bold">{stat.value}</p>
                    <div className="flex items-center gap-1 text-xs">
                      {stat.trend === 'up' ? (
                        <ArrowUpRight className="h-3 w-3 text-green-500" />
                      ) : (
                        <ArrowDownRight className="h-3 w-3 text-red-500" />
                      )}
                      <span className={stat.trend === 'up' ? 'text-green-500' : 'text-red-500'}>
                        {stat.change}
                      </span>
                      <span className="text-muted-foreground">from yesterday</span>
                    </div>
                  </div>
                  <div className={cn('p-3 rounded-xl bg-opacity-10', stat.color)}>
                    <stat.icon className={cn('h-6 w-6', stat.color)} />
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Agent Activity */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
        >
          <Card className="bg-card/50 border-border/50 h-full">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <Activity className="h-5 w-5 text-omnia-400" />
                Agent Activity
              </CardTitle>
              <CardDescription>Real-time agent status and progress</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {agentActivity.map((agent) => (
                <div key={agent.id} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className={cn(
                        'w-2 h-2 rounded-full',
                        agent.status === 'active' && 'bg-green-500 animate-pulse',
                        agent.status === 'busy' && 'bg-yellow-500',
                        agent.status === 'idle' && 'bg-gray-500',
                      )} />
                      <span className="text-sm font-medium">{agent.name}</span>
                    </div>
                    <Badge variant={
                      agent.status === 'active' ? 'success' :
                      agent.status === 'busy' ? 'warning' : 'secondary'
                    } className="text-[10px]">
                      {agent.status}
                    </Badge>
                  </div>
                  <p className="text-xs text-muted-foreground ml-5">{agent.task}</p>
                  <div className="ml-5 h-1.5 bg-secondary rounded-full overflow-hidden">
                    <motion.div
                      className="h-full bg-gradient-to-r from-omnia-500 to-omnia-400 rounded-full"
                      initial={{ width: 0 }}
                      animate={{ width: `${agent.progress}%` }}
                      transition={{ duration: 1.5, ease: 'easeOut' }}
                    />
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>
        </motion.div>

        {/* Recent Tasks */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
        >
          <Card className="bg-card/50 border-border/50 h-full">
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <CheckSquare className="h-5 w-5 text-omnia-400" />
                Recent Tasks
              </CardTitle>
              <CardDescription>Latest task assignments and status</CardDescription>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[320px]">
                <div className="space-y-3">
                  {recentTasks.map((task) => (
                    <div
                      key={task.id}
                      className="flex items-start gap-3 p-3 rounded-lg bg-accent/30 hover:bg-accent/50 transition-colors cursor-pointer"
                    >
                      <div className={cn(
                        'w-2 h-2 rounded-full mt-2 flex-shrink-0',
                        task.status === 'completed' && 'bg-green-500',
                        task.status === 'in_progress' && 'bg-yellow-500',
                        task.status === 'pending' && 'bg-gray-500',
                      )} />
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium truncate">{task.title}</p>
                        <p className="text-xs text-muted-foreground">{task.agent}</p>
                        <div className="flex items-center gap-2 mt-1">
                          <Badge variant={
                            task.priority === 'high' ? 'destructive' :
                            task.priority === 'medium' ? 'warning' : 'secondary'
                          } className="text-[10px] h-4">
                            {task.priority}
                          </Badge>
                          <span className="text-[10px] text-muted-foreground">{task.time}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </motion.div>

        {/* Right Column - Notifications & Meetings */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.5 }}
          className="space-y-6"
        >
          {/* Notifications */}
          <Card className="bg-card/50 border-border/50">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-lg">
                <Bell className="h-5 w-5 text-omnia-400" />
                Notifications
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {notifications.map((notif) => (
                  <div
                    key={notif.id}
                    className="flex items-start gap-3 p-2 rounded-lg hover:bg-accent/50 transition-colors cursor-pointer"
                  >
                    <div className={cn(
                      'w-2 h-2 rounded-full mt-1.5 flex-shrink-0',
                      notif.type === 'success' && 'bg-green-500',
                      notif.type === 'info' && 'bg-blue-500',
                      notif.type === 'warning' && 'bg-yellow-500',
                      notif.type === 'error' && 'bg-red-500',
                    )} />
                    <div className="flex-1">
                      <p className="text-sm font-medium">{notif.title}</p>
                      <p className="text-xs text-muted-foreground">{notif.message}</p>
                      <p className="text-[10px] text-muted-foreground/60 mt-0.5">{notif.time}</p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Upcoming Meetings */}
          <Card className="bg-card/50 border-border/50">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2 text-lg">
                <Calendar className="h-5 w-5 text-omnia-400" />
                Today&apos;s Meetings
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {upcomingMeetings.map((meeting) => (
                  <div
                    key={meeting.id}
                    className="flex items-center gap-3 p-3 rounded-lg bg-accent/30 hover:bg-accent/50 transition-colors cursor-pointer"
                  >
                    <div className="flex flex-col items-center justify-center w-12 h-12 rounded-lg bg-omnia-500/10 border border-omnia-500/20">
                      <Clock className="h-4 w-4 text-omnia-400" />
                      <span className="text-[10px] text-omnia-400 font-medium">{meeting.time.split(' ')[0]}</span>
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">{meeting.title}</p>
                      <div className="flex items-center gap-2 text-xs text-muted-foreground">
                        <span>{meeting.time}</span>
                        <span>•</span>
                        <span>{meeting.duration}</span>
                        <span>•</span>
                        <span>{meeting.attendees} attendees</span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* AI Status Banner */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6 }}
      >
        <Card className="bg-gradient-to-r from-omnia-950/50 to-omnia-900/30 border-omnia-500/20">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="relative">
                  <div className="w-12 h-12 rounded-full bg-omnia-500/20 flex items-center justify-center">
                    <Bot className="h-6 w-6 text-omnia-400" />
                  </div>
                  <div className="absolute -bottom-0.5 -right-0.5 w-4 h-4 rounded-full bg-green-500 border-2 border-background" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold">omnia is Active</h3>
                  <p className="text-sm text-muted-foreground">
                    5 agents running • 12 tasks queued • All systems operational
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <div className="flex -space-x-2">
                  {[1, 2, 3, 4].map((i) => (
                    <Avatar key={i} className="w-8 h-8 border-2 border-background">
                      <AvatarFallback className="bg-omnia-500/20 text-omnia-400 text-xs">
                        A{i}
                      </AvatarFallback>
                    </Avatar>
                  ))}
                </div>
                <Button variant="outline" size="sm" className="border-omnia-500/30 text-omnia-400 hover:bg-omnia-500/10">
                  View All
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  );
}
