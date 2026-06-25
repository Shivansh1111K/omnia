'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Brain,
  Search,
  Clock,
  Tag,
  Trash2,
  Filter,
  Database,
  Sparkles,
  Zap,
  Layers,
  Save,
  MessageSquare,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';

interface MemoryItem {
  id: string;
  type: 'short_term' | 'long_term' | 'semantic' | 'episodic' | 'task' | 'workspace';
  content: string;
  tags: string[];
  timestamp: string;
  importance: number;
  size: string;
}

const memoryItems: MemoryItem[] = [
  {
    id: '1',
    type: 'short_term',
    content: 'User asked to schedule a meeting with the engineering team for next Tuesday at 2pm',
    tags: ['meeting', 'scheduling', 'engineering'],
    timestamp: '2 min ago',
    importance: 85,
    size: '2.3 KB',
  },
  {
    id: '2',
    type: 'long_term',
    content: 'User prefers morning meetings before 11am. Avoids Friday afternoons. Timezone: EST.',
    tags: ['preferences', 'schedule', 'user_profile'],
    timestamp: '1 week ago',
    importance: 95,
    size: '1.8 KB',
  },
  {
    id: '3',
    type: 'semantic',
    content: 'Q2 sales target was $500K. Current progress: $420K (84%). Top product: Enterprise Suite.',
    tags: ['sales', 'quarterly', 'targets'],
    timestamp: '3 days ago',
    importance: 90,
    size: '3.1 KB',
  },
  {
    id: '4',
    type: 'episodic',
    content: 'User successfully onboarded 3 new team members using the AI workflow automation feature.',
    tags: ['onboarding', 'team', 'workflow'],
    timestamp: '2 weeks ago',
    importance: 75,
    size: '4.2 KB',
  },
  {
    id: '5',
    type: 'task',
    content: 'Pending: Generate monthly analytics report, Update CRM pipeline, Review code PRs #234-240',
    tags: ['tasks', 'analytics', 'crm', 'code_review'],
    timestamp: '5 min ago',
    importance: 88,
    size: '1.5 KB',
  },
  {
    id: '6',
    type: 'workspace',
    content: 'Project Alpha: Deadline June 30. Team: 8 members. Tech stack: Next.js, FastAPI, PostgreSQL.',
    tags: ['project', 'alpha', 'tech_stack'],
    timestamp: '1 day ago',
    importance: 92,
    size: '2.7 KB',
  },
];

const memoryTypes = [
  { id: 'all', label: 'All Memories', icon: Database },
  { id: 'short_term', label: 'Short-Term', icon: Clock },
  { id: 'long_term', label: 'Long-Term', icon: Save },
  { id: 'semantic', label: 'Semantic', icon: Brain },
  { id: 'episodic', label: 'Episodic', icon: MessageSquare },
  { id: 'task', label: 'Task', icon: Zap },
  { id: 'workspace', label: 'Workspace', icon: Layers },
];

const typeColors = {
  short_term: 'bg-blue-500/20 text-blue-400',
  long_term: 'bg-purple-500/20 text-purple-400',
  semantic: 'bg-green-500/20 text-green-400',
  episodic: 'bg-yellow-500/20 text-yellow-400',
  task: 'bg-orange-500/20 text-orange-400',
  workspace: 'bg-omnia-500/20 text-omnia-400',
};

export default function MemoryPage() {
  const [activeType, setActiveType] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredItems = memoryItems.filter((item) => {
    const matchesType = activeType === 'all' || item.type === activeType;
    const matchesSearch =
      item.content.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.tags.some((tag) => tag.toLowerCase().includes(searchQuery.toLowerCase()));
    return matchesType && matchesSearch;
  });

  const totalSize = memoryItems.reduce((sum, item) => sum + parseFloat(item.size), 0);
  const memoryUsage = 68; // Percentage

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Memory</h1>
          <p className="text-muted-foreground mt-1">AI memory system and knowledge base</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Sparkles className="h-4 w-4" />
          Optimize Memory
        </Button>
      </div>

      {/* Memory Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-muted-foreground">Memory Usage</p>
              <Brain className="h-5 w-5 text-omnia-400" />
            </div>
            <p className="text-2xl font-bold">{memoryUsage}%</p>
            <Progress value={memoryUsage} className="mt-2" />
            <p className="text-xs text-muted-foreground mt-1">{totalSize.toFixed(1)} KB used</p>
          </CardContent>
        </Card>
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-muted-foreground">Total Memories</p>
              <Database className="h-5 w-5 text-omnia-400" />
            </div>
            <p className="text-2xl font-bold">{memoryItems.length}</p>
            <p className="text-xs text-muted-foreground mt-1">Across all memory types</p>
          </CardContent>
        </Card>
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between mb-2">
              <p className="text-sm text-muted-foreground">Avg Importance</p>
              <Zap className="h-5 w-5 text-omnia-400" />
            </div>
            <p className="text-2xl font-bold">
              {(memoryItems.reduce((sum, item) => sum + item.importance, 0) / memoryItems.length).toFixed(0)}%
            </p>
            <p className="text-xs text-muted-foreground mt-1">Based on memory relevance</p>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search memories..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
      </div>

      <Tabs value={activeType} onValueChange={setActiveType}>
        <TabsList className="bg-card border flex-wrap h-auto">
          {memoryTypes.map((type) => (
            <TabsTrigger key={type.id} value={type.id} className="gap-1 text-xs">
              <type.icon className="h-3 w-3" />
              {type.label}
            </TabsTrigger>
          ))}
        </TabsList>
      </Tabs>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filteredItems.map((item, index) => (
          <motion.div
            key={item.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
          >
            <Card className="bg-card/50 border-border/50 hover:border-omnia-500/20 transition-colors group">
              <CardContent className="p-5">
                <div className="flex items-start justify-between mb-3">
                  <Badge variant="outline" className={cn('text-[10px]', typeColors[item.type])}>
                    {item.type.replace('_', '-').toUpperCase()}
                  </Badge>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-muted-foreground">{item.timestamp}</span>
                    <Button variant="ghost" size="icon" className="h-6 w-6 opacity-0 group-hover:opacity-100">
                      <Trash2 className="h-3 w-3 text-destructive" />
                    </Button>
                  </div>
                </div>

                <p className="text-sm mb-3">{item.content}</p>

                <div className="flex items-center justify-between">
                  <div className="flex flex-wrap gap-1">
                    {item.tags.map((tag) => (
                      <Badge key={tag} variant="secondary" className="text-[10px]">
                        <Tag className="h-2.5 w-2.5 mr-1" />
                        {tag}
                      </Badge>
                    ))}
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-muted-foreground">{item.size}</span>
                    <div className="flex items-center gap-1">
                      <Zap className="h-3 w-3 text-omnia-400" />
                      <span className="text-xs text-omnia-400">{item.importance}%</span>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
