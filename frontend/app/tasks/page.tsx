'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Plus,
  Search,
  Filter,
  CheckSquare,
  Clock,
  AlertTriangle,
  AlertCircle,
  CheckCircle2,
  Circle,
  MoreHorizontal,
  Calendar,
  Bot,
  ArrowUpDown,
} from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { cn } from '@/lib/utils';

interface Task {
  id: string;
  title: string;
  description: string;
  status: 'pending' | 'in_progress' | 'completed' | 'failed';
  priority: 'low' | 'medium' | 'high' | 'critical';
  assignedAgent: string;
  dueDate: string;
  createdAt: string;
  tags: string[];
}

const tasks: Task[] = [
  {
    id: '1',
    title: 'Generate Q2 Sales Report',
    description: 'Analyze Q2 sales data and generate comprehensive report with charts',
    status: 'in_progress',
    priority: 'high',
    assignedAgent: 'Analytics Agent',
    dueDate: '2024-06-20',
    createdAt: '2024-06-15',
    tags: ['report', 'sales', 'quarterly'],
  },
  {
    id: '2',
    title: 'Schedule Team Meeting',
    description: 'Find available slots for all team members and send calendar invites',
    status: 'completed',
    priority: 'medium',
    assignedAgent: 'Calendar Agent',
    dueDate: '2024-06-16',
    createdAt: '2024-06-14',
    tags: ['meeting', 'scheduling'],
  },
  {
    id: '3',
    title: 'Research Competitor Analysis',
    description: 'Gather data on top 5 competitors and create comparison matrix',
    status: 'pending',
    priority: 'high',
    assignedAgent: 'Research Agent',
    dueDate: '2024-06-22',
    createdAt: '2024-06-15',
    tags: ['research', 'competitors'],
  },
  {
    id: '4',
    title: 'Send Follow-up Emails',
    description: 'Send personalized follow-up emails to 50 leads from last campaign',
    status: 'in_progress',
    priority: 'low',
    assignedAgent: 'Email Agent',
    dueDate: '2024-06-18',
    createdAt: '2024-06-13',
    tags: ['email', 'leads', 'marketing'],
  },
  {
    id: '5',
    title: 'Update CRM Records',
    description: 'Sync latest customer interactions and update deal stages',
    status: 'completed',
    priority: 'medium',
    assignedAgent: 'CRM Agent',
    dueDate: '2024-06-15',
    createdAt: '2024-06-12',
    tags: ['crm', 'data'],
  },
  {
    id: '6',
    title: 'Fix Production Bug #234',
    description: 'Critical bug causing payment failures - needs immediate attention',
    status: 'failed',
    priority: 'critical',
    assignedAgent: 'Coding Agent',
    dueDate: '2024-06-15',
    createdAt: '2024-06-15',
    tags: ['bug', 'production', 'urgent'],
  },
  {
    id: '7',
    title: 'Deploy New Feature',
    description: 'Deploy the new dashboard feature to production environment',
    status: 'pending',
    priority: 'high',
    assignedAgent: 'DevOps Agent',
    dueDate: '2024-06-19',
    createdAt: '2024-06-14',
    tags: ['deployment', 'feature'],
  },
  {
    id: '8',
    title: 'Customer Support Ticket #456',
    description: 'Resolve customer issue with account access',
    status: 'in_progress',
    priority: 'medium',
    assignedAgent: 'Support Agent',
    dueDate: '2024-06-16',
    createdAt: '2024-06-15',
    tags: ['support', 'customer'],
  },
];

const statusConfig = {
  pending: { icon: Circle, color: 'text-gray-500', bg: 'bg-gray-500/10', label: 'Pending' },
  in_progress: { icon: Clock, color: 'text-yellow-500', bg: 'bg-yellow-500/10', label: 'In Progress' },
  completed: { icon: CheckCircle2, color: 'text-green-500', bg: 'bg-green-500/10', label: 'Completed' },
  failed: { icon: AlertCircle, color: 'text-red-500', bg: 'bg-red-500/10', label: 'Failed' },
};

const priorityConfig = {
  low: { color: 'bg-blue-500/20 text-blue-400 border-blue-500/30', icon: ArrowUpDown },
  medium: { color: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30', icon: AlertTriangle },
  high: { color: 'bg-orange-500/20 text-orange-400 border-orange-500/30', icon: AlertTriangle },
  critical: { color: 'bg-red-500/20 text-red-400 border-red-500/30', icon: AlertCircle },
};

export default function TasksPage() {
  const [activeTab, setActiveTab] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredTasks = tasks.filter((task) => {
    const matchesTab = activeTab === 'all' || task.status === activeTab;
    const matchesSearch =
      task.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      task.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      task.assignedAgent.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesTab && matchesSearch;
  });

  const taskCounts = {
    all: tasks.length,
    pending: tasks.filter((t) => t.status === 'pending').length,
    in_progress: tasks.filter((t) => t.status === 'in_progress').length,
    completed: tasks.filter((t) => t.status === 'completed').length,
    failed: tasks.filter((t) => t.status === 'failed').length,
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Tasks</h1>
          <p className="text-muted-foreground mt-1">Manage and track AI agent tasks</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Plus className="h-4 w-4" />
          New Task
        </Button>
      </div>

      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search tasks..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="bg-card border">
          <TabsTrigger value="all" className="gap-2">
            All <Badge variant="secondary" className="text-[10px]">{taskCounts.all}</Badge>
          </TabsTrigger>
          <TabsTrigger value="pending" className="gap-2">
            Pending <Badge variant="secondary" className="text-[10px]">{taskCounts.pending}</Badge>
          </TabsTrigger>
          <TabsTrigger value="in_progress" className="gap-2">
            In Progress <Badge variant="secondary" className="text-[10px]">{taskCounts.in_progress}</Badge>
          </TabsTrigger>
          <TabsTrigger value="completed" className="gap-2">
            Completed <Badge variant="secondary" className="text-[10px]">{taskCounts.completed}</Badge>
          </TabsTrigger>
          <TabsTrigger value="failed" className="gap-2">
            Failed <Badge variant="secondary" className="text-[10px]">{taskCounts.failed}</Badge>
          </TabsTrigger>
        </TabsList>
      </Tabs>

      <div className="space-y-3">
        {filteredTasks.map((task, index) => {
          const status = statusConfig[task.status];
          const priority = priorityConfig[task.priority];
          const StatusIcon = status.icon;
          const PriorityIcon = priority.icon;

          return (
            <motion.div
              key={task.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
            >
              <Card className="bg-card/50 border-border/50 hover:border-omnia-500/20 transition-colors group">
                <CardContent className="p-4">
                  <div className="flex items-start gap-4">
                    <div className={cn('w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0', status.bg)}>
                      <StatusIcon className={cn('h-5 w-5', status.color)} />
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-start justify-between gap-4">
                        <div>
                          <h3 className="font-semibold text-sm">{task.title}</h3>
                          <p className="text-xs text-muted-foreground mt-0.5">{task.description}</p>
                        </div>
                        <DropdownMenu>
                          <DropdownMenuTrigger asChild>
                            <Button variant="ghost" size="icon" className="h-8 w-8 opacity-0 group-hover:opacity-100">
                              <MoreHorizontal className="h-4 w-4" />
                            </Button>
                          </DropdownMenuTrigger>
                          <DropdownMenuContent align="end">
                            <DropdownMenuItem>View Details</DropdownMenuItem>
                            <DropdownMenuItem>Edit Task</DropdownMenuItem>
                            <DropdownMenuItem>Reassign</DropdownMenuItem>
                            <DropdownMenuItem className="text-destructive">Delete</DropdownMenuItem>
                          </DropdownMenuContent>
                        </DropdownMenu>
                      </div>

                      <div className="flex items-center gap-3 mt-3 flex-wrap">
                        <Badge variant="outline" className={cn('text-[10px] h-5', priority.color)}>
                          <PriorityIcon className="h-3 w-3 mr-1" />
                          {task.priority}
                        </Badge>

                        <div className="flex items-center gap-1 text-xs text-muted-foreground">
                          <Bot className="h-3 w-3" />
                          {task.assignedAgent}
                        </div>

                        <div className="flex items-center gap-1 text-xs text-muted-foreground">
                          <Calendar className="h-3 w-3" />
                          Due {task.dueDate}
                        </div>

                        <div className="flex gap-1">
                          {task.tags.map((tag) => (
                            <Badge key={tag} variant="secondary" className="text-[10px] h-4">
                              {tag}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
