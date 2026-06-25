'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  BarChart3,
  TrendingUp,
  TrendingDown,
  Users,
  Bot,
  Clock,
  CheckCircle2,
  AlertCircle,
  Activity,
  Zap,
  ArrowUpRight,
  ArrowDownRight,
  Calendar,
  Target,
  Cpu,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';

const stats = [
  { label: 'Total Tasks', value: '2,847', change: '+12%', trend: 'up', icon: CheckCircle2 },
  { label: 'Success Rate', value: '96.8%', change: '+2.3%', trend: 'up', icon: Target },
  { label: 'Active Agents', value: '15', change: '+3', trend: 'up', icon: Bot },
  { label: 'Time Saved', value: '456h', change: '+48h', trend: 'up', icon: Clock },
];

const agentPerformance = [
  { name: 'Supervisor Agent', tasks: 1247, success: 99.2, avgTime: '2.3s', status: 'active' },
  { name: 'Email Agent', tasks: 2341, success: 99.1, avgTime: '1.8s', status: 'active' },
  { name: 'Research Agent', tasks: 1234, success: 96.7, avgTime: '15.2s', status: 'busy' },
  { name: 'Coding Agent', tasks: 3456, success: 93.4, avgTime: '8.5s', status: 'idle' },
  { name: 'Browser Agent', tasks: 4321, success: 94.2, avgTime: '12.1s', status: 'active' },
  { name: 'Support Agent', tasks: 4567, success: 98.8, avgTime: '3.2s', status: 'active' },
];

const weeklyData = [
  { day: 'Mon', tasks: 145, completed: 132 },
  { day: 'Tue', tasks: 189, completed: 175 },
  { day: 'Wed', tasks: 234, completed: 218 },
  { day: 'Thu', tasks: 198, completed: 185 },
  { day: 'Fri', tasks: 267, completed: 245 },
  { day: 'Sat', tasks: 89, completed: 82 },
  { day: 'Sun', tasks: 56, completed: 52 },
];

const recentActivity = [
  { id: '1', agent: 'Email Agent', action: 'Sent 45 emails', time: '2 min ago', type: 'success' },
  { id: '2', agent: 'Research Agent', action: 'Completed market analysis', time: '5 min ago', type: 'success' },
  { id: '3', agent: 'Calendar Agent', action: 'Scheduled 3 meetings', time: '8 min ago', type: 'success' },
  { id: '4', agent: 'Browser Agent', action: 'Failed to login to portal', time: '12 min ago', type: 'error' },
  { id: '5', agent: 'CRM Agent', action: 'Updated 23 contact records', time: '15 min ago', type: 'success' },
  { id: '6', agent: 'Coding Agent', action: 'Fixed bug #234 in production', time: '20 min ago', type: 'success' },
];

export default function AnalyticsPage() {
  const [timeRange, setTimeRange] = useState('week');

  const maxTasks = Math.max(...weeklyData.map((d) => d.tasks));

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Analytics</h1>
          <p className="text-muted-foreground mt-1">Monitor AI agent performance and workspace metrics</p>
        </div>
        <Tabs value={timeRange} onValueChange={setTimeRange}>
          <TabsList className="bg-card border">
            <TabsTrigger value="day">Day</TabsTrigger>
            <TabsTrigger value="week">Week</TabsTrigger>
            <TabsTrigger value="month">Month</TabsTrigger>
            <TabsTrigger value="year">Year</TabsTrigger>
          </TabsList>
        </Tabs>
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
            <Card className="bg-card/50 border-border/50">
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
                    </div>
                  </div>
                  <div className="p-3 rounded-xl bg-omnia-500/10">
                    <stat.icon className="h-6 w-6 text-omnia-400" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Weekly Chart */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          className="lg:col-span-2"
        >
          <Card className="bg-card/50 border-border/50">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BarChart3 className="h-5 w-5 text-omnia-400" />
                Task Completion Overview
              </CardTitle>
              <CardDescription>Tasks created vs completed over the week</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex items-end gap-3 h-64">
                {weeklyData.map((data, index) => (
                  <div key={data.day} className="flex-1 flex flex-col items-center gap-2">
                    <div className="w-full flex gap-1 items-end" style={{ height: '200px' }}>
                      <div
                        className="flex-1 bg-omnia-500/30 rounded-t-sm transition-all hover:bg-omnia-500/50"
                        style={{ height: `${(data.tasks / maxTasks) * 100}%` }}
                      />
                      <div
                        className="flex-1 bg-green-500/30 rounded-t-sm transition-all hover:bg-green-500/50"
                        style={{ height: `${(data.completed / maxTasks) * 100}%` }}
                      />
                    </div>
                    <span className="text-xs text-muted-foreground">{data.day}</span>
                  </div>
                ))}
              </div>
              <div className="flex items-center justify-center gap-6 mt-4">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-sm bg-omnia-500/30" />
                  <span className="text-xs text-muted-foreground">Created</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-sm bg-green-500/30" />
                  <span className="text-xs text-muted-foreground">Completed</span>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Recent Activity */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
        >
          <Card className="bg-card/50 border-border/50">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Activity className="h-5 w-5 text-omnia-400" />
                Recent Activity
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {recentActivity.map((activity) => (
                  <div key={activity.id} className="flex items-start gap-3">
                    <div className={cn(
                      'w-2 h-2 rounded-full mt-2 flex-shrink-0',
                      activity.type === 'success' ? 'bg-green-500' : 'bg-red-500'
                    )} />
                    <div>
                      <p className="text-sm font-medium">{activity.agent}</p>
                      <p className="text-xs text-muted-foreground">{activity.action}</p>
                      <p className="text-[10px] text-muted-foreground/60">{activity.time}</p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Agent Performance Table */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.5 }}
      >
        <Card className="bg-card/50 border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Cpu className="h-5 w-5 text-omnia-400" />
              Agent Performance
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border/50">
                    <th className="text-left py-3 px-4 text-xs font-medium text-muted-foreground">Agent</th>
                    <th className="text-left py-3 px-4 text-xs font-medium text-muted-foreground">Tasks</th>
                    <th className="text-left py-3 px-4 text-xs font-medium text-muted-foreground">Success Rate</th>
                    <th className="text-left py-3 px-4 text-xs font-medium text-muted-foreground">Avg Response</th>
                    <th className="text-left py-3 px-4 text-xs font-medium text-muted-foreground">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {agentPerformance.map((agent) => (
                    <tr key={agent.name} className="border-b border-border/30 hover:bg-accent/30 transition-colors">
                      <td className="py-3 px-4 text-sm font-medium">{agent.name}</td>
                      <td className="py-3 px-4 text-sm">{agent.tasks.toLocaleString()}</td>
                      <td className="py-3 px-4">
                        <div className="flex items-center gap-2">
                          <Progress value={agent.success} className="w-20 h-1.5" />
                          <span className="text-sm">{agent.success}%</span>
                        </div>
                      </td>
                      <td className="py-3 px-4 text-sm">{agent.avgTime}</td>
                      <td className="py-3 px-4">
                        <Badge variant={agent.status === 'active' ? 'success' : 'warning'} className="text-[10px]">
                          {agent.status}
                        </Badge>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </div>
  );
}
