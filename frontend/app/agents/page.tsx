'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Bot,
  Play,
  Pause,
  Settings,
  Plus,
  Search,
  Filter,
  Cpu,
  Mail,
  Calendar,
  Globe,
  BarChart3,
  Code,
  Bug,
  Rocket,
  Megaphone,
  Headphones,
  Shield,
  Brain,
  Wrench,
  Sparkles,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { cn } from '@/lib/utils';

interface Agent {
  id: string;
  name: string;
  description: string;
  icon: React.ElementType;
  status: 'active' | 'idle' | 'busy' | 'offline';
  category: string;
  tasksCompleted: number;
  successRate: number;
  lastActive: string;
  capabilities: string[];
}

const agents: Agent[] = [
  {
    id: 'supervisor',
    name: 'Supervisor Agent',
    description: 'Orchestrates all agents, manages workflow, and ensures task completion',
    icon: Shield,
    status: 'active',
    category: 'Core',
    tasksCompleted: 1247,
    successRate: 99.2,
    lastActive: '2 min ago',
    capabilities: ['Workflow Orchestration', 'Task Delegation', 'Error Recovery'],
  },
  {
    id: 'planner',
    name: 'Planner Agent',
    description: 'Creates execution plans, breaks down complex tasks into subtasks',
    icon: Brain,
    status: 'active',
    category: 'Core',
    tasksCompleted: 892,
    successRate: 97.8,
    lastActive: '5 min ago',
    capabilities: ['Task Planning', 'Dependency Analysis', 'Timeline Estimation'],
  },
  {
    id: 'memory',
    name: 'Memory Agent',
    description: 'Manages short-term and long-term memory, semantic search',
    icon: Cpu,
    status: 'active',
    category: 'Core',
    tasksCompleted: 3456,
    successRate: 98.5,
    lastActive: '1 min ago',
    capabilities: ['Semantic Search', 'Context Retrieval', 'Memory Consolidation'],
  },
  {
    id: 'execution',
    name: 'Execution Agent',
    description: 'Executes planned tasks, handles API calls and integrations',
    icon: Wrench,
    status: 'busy',
    category: 'Core',
    tasksCompleted: 5678,
    successRate: 96.3,
    lastActive: 'Now',
    capabilities: ['API Integration', 'Data Processing', 'Automation'],
  },
  {
    id: 'email',
    name: 'Email Agent',
    description: 'Reads, composes, and sends emails, manages inbox',
    icon: Mail,
    status: 'active',
    category: 'Workspace',
    tasksCompleted: 2341,
    successRate: 99.1,
    lastActive: '3 min ago',
    capabilities: ['Email Drafting', 'Inbox Management', 'Follow-up Tracking'],
  },
  {
    id: 'calendar',
    name: 'Calendar Agent',
    description: 'Schedules meetings, manages calendar, sends reminders',
    icon: Calendar,
    status: 'idle',
    category: 'Workspace',
    tasksCompleted: 1876,
    successRate: 98.9,
    lastActive: '15 min ago',
    capabilities: ['Meeting Scheduling', 'Conflict Resolution', 'Reminder Management'],
  },
  {
    id: 'crm',
    name: 'CRM Agent',
    description: 'Manages customer relationships, tracks deals and contacts',
    icon: Users,
    status: 'active',
    category: 'Workspace',
    tasksCompleted: 1543,
    successRate: 97.5,
    lastActive: '8 min ago',
    capabilities: ['Contact Management', 'Deal Tracking', 'Pipeline Analysis'],
  },
  {
    id: 'analytics',
    name: 'Analytics Agent',
    description: 'Generates reports, analyzes data, creates visualizations',
    icon: BarChart3,
    status: 'busy',
    category: 'Workspace',
    tasksCompleted: 678,
    successRate: 95.8,
    lastActive: 'Now',
    capabilities: ['Report Generation', 'Data Visualization', 'Trend Analysis'],
  },
  {
    id: 'browser',
    name: 'Browser Automation Agent',
    description: 'Automates web browsing, form filling, data extraction',
    icon: Globe,
    status: 'active',
    category: 'Automation',
    tasksCompleted: 4321,
    successRate: 94.2,
    lastActive: '4 min ago',
    capabilities: ['Web Scraping', 'Form Filling', 'Multi-step Workflows'],
  },
  {
    id: 'research',
    name: 'Research Agent',
    description: 'Conducts web research, summarizes findings, fact-checks',
    icon: Search,
    status: 'busy',
    category: 'Automation',
    tasksCompleted: 1234,
    successRate: 96.7,
    lastActive: 'Now',
    capabilities: ['Web Research', 'Fact Checking', 'Source Verification'],
  },
  {
    id: 'coding',
    name: 'Coding Agent',
    description: 'Writes, reviews, and debugs code across multiple languages',
    icon: Code,
    status: 'idle',
    category: 'Development',
    tasksCompleted: 3456,
    successRate: 93.4,
    lastActive: '30 min ago',
    capabilities: ['Code Generation', 'Code Review', 'Bug Fixing'],
  },
  {
    id: 'qa',
    name: 'QA Agent',
    description: 'Tests applications, finds bugs, generates test cases',
    icon: Bug,
    status: 'active',
    category: 'Development',
    tasksCompleted: 2345,
    successRate: 98.1,
    lastActive: '10 min ago',
    capabilities: ['Test Case Generation', 'Bug Detection', 'Regression Testing'],
  },
  {
    id: 'devops',
    name: 'DevOps Agent',
    description: 'Manages deployments, monitors infrastructure, handles CI/CD',
    icon: Rocket,
    status: 'active',
    category: 'Development',
    tasksCompleted: 876,
    successRate: 97.2,
    lastActive: '12 min ago',
    capabilities: ['CI/CD Pipeline', 'Infrastructure Monitoring', 'Deployment Automation'],
  },
  {
    id: 'marketing',
    name: 'Marketing Agent',
    description: 'Creates content, manages campaigns, analyzes performance',
    icon: Megaphone,
    status: 'idle',
    category: 'Business',
    tasksCompleted: 654,
    successRate: 95.5,
    lastActive: '1 hour ago',
    capabilities: ['Content Creation', 'Campaign Management', 'Performance Analysis'],
  },
  {
    id: 'support',
    name: 'Support Agent',
    description: 'Handles customer support tickets, provides solutions',
    icon: Headphones,
    status: 'active',
    category: 'Business',
    tasksCompleted: 4567,
    successRate: 98.8,
    lastActive: '1 min ago',
    capabilities: ['Ticket Resolution', 'Knowledge Base Search', 'Escalation Management'],
  },
];

const categories = ['All', 'Core', 'Workspace', 'Automation', 'Development', 'Business'];

function Users(props: any) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
      <circle cx="9" cy="7" r="4" />
      <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
      <path d="M16 3.13a4 4 0 0 1 0 7.75" />
    </svg>
  );
}

export default function AgentsPage() {
  const [activeCategory, setActiveCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredAgents = agents.filter((agent) => {
    const matchesCategory = activeCategory === 'All' || agent.category === activeCategory;
    const matchesSearch =
      agent.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      agent.description.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCategory && matchesSearch;
  });

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">AI Agents</h1>
          <p className="text-muted-foreground mt-1">Manage and monitor your AI workforce</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Plus className="h-4 w-4" />
          Create Agent
        </Button>
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search agents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
        <Tabs value={activeCategory} onValueChange={setActiveCategory}>
          <TabsList className="bg-card border">
            {categories.map((cat) => (
              <TabsTrigger key={cat} value={cat} className="text-xs">
                {cat}
              </TabsTrigger>
            ))}
          </TabsList>
        </Tabs>
      </div>

      {/* Agents Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {filteredAgents.map((agent, index) => (
          <motion.div
            key={agent.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
          >
            <Card className="agent-card bg-card/50 border-border/50 hover:border-omnia-500/30 transition-all cursor-pointer group">
              <CardContent className="p-5">
                <div className="flex items-start justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div className={cn(
                      'w-10 h-10 rounded-xl flex items-center justify-center',
                      agent.status === 'active' && 'bg-green-500/10 text-green-500',
                      agent.status === 'busy' && 'bg-yellow-500/10 text-yellow-500',
                      agent.status === 'idle' && 'bg-blue-500/10 text-blue-500',
                      agent.status === 'offline' && 'bg-gray-500/10 text-gray-500',
                    )}>
                      <agent.icon className="h-5 w-5" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-sm">{agent.name}</h3>
                      <Badge variant={
                        agent.status === 'active' ? 'success' :
                        agent.status === 'busy' ? 'warning' :
                        agent.status === 'idle' ? 'info' : 'secondary'
                      } className="text-[10px] h-4 mt-0.5">
                        {agent.status}
                      </Badge>
                    </div>
                  </div>
                  <Button variant="ghost" size="icon" className="h-8 w-8 opacity-0 group-hover:opacity-100 transition-opacity">
                    <Settings className="h-4 w-4" />
                  </Button>
                </div>

                <p className="text-xs text-muted-foreground mb-4 line-clamp-2">{agent.description}</p>

                <div className="grid grid-cols-3 gap-2 mb-4">
                  <div className="text-center p-2 rounded-lg bg-accent/30">
                    <p className="text-lg font-bold">{agent.tasksCompleted.toLocaleString()}</p>
                    <p className="text-[10px] text-muted-foreground">Tasks</p>
                  </div>
                  <div className="text-center p-2 rounded-lg bg-accent/30">
                    <p className="text-lg font-bold">{agent.successRate}%</p>
                    <p className="text-[10px] text-muted-foreground">Success</p>
                  </div>
                  <div className="text-center p-2 rounded-lg bg-accent/30">
                    <p className="text-lg font-bold">{agent.lastActive}</p>
                    <p className="text-[10px] text-muted-foreground">Active</p>
                  </div>
                </div>

                <div className="flex flex-wrap gap-1">
                  {agent.capabilities.slice(0, 2).map((cap) => (
                    <Badge key={cap} variant="secondary" className="text-[10px]">
                      {cap}
                    </Badge>
                  ))}
                  {agent.capabilities.length > 2 && (
                    <Badge variant="secondary" className="text-[10px]">
                      +{agent.capabilities.length - 2}
                    </Badge>
                  )}
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
