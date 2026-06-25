'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Users,
  Plus,
  Search,
  Phone,
  Mail,
  MapPin,
  DollarSign,
  TrendingUp,
  TrendingDown,
  MoreHorizontal,
  Filter,
  Star,
  Building2,
  User,
  Bot,
  Sparkles,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';

interface Contact {
  id: string;
  name: string;
  email: string;
  phone: string;
  company: string;
  title: string;
  status: 'lead' | 'prospect' | 'customer' | 'churned';
  value: number;
  lastContact: string;
  rating: number;
}

interface Deal {
  id: string;
  name: string;
  company: string;
  value: number;
  stage: 'lead' | 'qualified' | 'proposal' | 'negotiation' | 'closed_won' | 'closed_lost';
  probability: number;
  expectedClose: string;
  assignedAgent: string;
}

const contacts: Contact[] = [
  { id: '1', name: 'John Smith', email: 'john@acme.com', phone: '+1 555-0123', company: 'Acme Corp', title: 'CTO', status: 'customer', value: 125000, lastContact: '2 days ago', rating: 5 },
  { id: '2', name: 'Sarah Johnson', email: 'sarah@techcorp.com', phone: '+1 555-0456', company: 'TechCorp', title: 'VP Sales', status: 'prospect', value: 75000, lastContact: '1 week ago', rating: 4 },
  { id: '3', name: 'Mike Chen', email: 'mike@startup.io', phone: '+1 555-0789', company: 'StartupIO', title: 'CEO', status: 'lead', value: 50000, lastContact: '3 days ago', rating: 3 },
  { id: '4', name: 'Emily Davis', email: 'emily@enterprise.com', phone: '+1 555-0321', company: 'Enterprise Inc', title: 'Director', status: 'customer', value: 200000, lastContact: 'Yesterday', rating: 5 },
  { id: '5', name: 'Alex Wilson', email: 'alex@growth.co', phone: '+1 555-0654', company: 'Growth Co', title: 'Manager', status: 'prospect', value: 45000, lastContact: '5 days ago', rating: 4 },
];

const deals: Deal[] = [
  { id: '1', name: 'Enterprise License', company: 'Acme Corp', value: 125000, stage: 'negotiation', probability: 80, expectedClose: 'Jun 30', assignedAgent: 'CRM Agent' },
  { id: '2', name: 'Team Package', company: 'TechCorp', value: 45000, stage: 'proposal', probability: 60, expectedClose: 'Jul 15', assignedAgent: 'Sales Agent' },
  { id: '3', name: 'Starter Plan', company: 'StartupIO', value: 12000, stage: 'qualified', probability: 40, expectedClose: 'Jul 30', assignedAgent: 'CRM Agent' },
  { id: '4', name: 'Custom Integration', company: 'Enterprise Inc', value: 200000, stage: 'closed_won', probability: 100, expectedClose: 'Jun 15', assignedAgent: 'Dev Agent' },
  { id: '5', name: 'Annual Contract', company: 'Growth Co', value: 85000, stage: 'lead', probability: 20, expectedClose: 'Aug 1', assignedAgent: 'CRM Agent' },
];

const stageConfig = {
  lead: { label: 'Lead', color: 'bg-gray-500/20 text-gray-400' },
  qualified: { label: 'Qualified', color: 'bg-blue-500/20 text-blue-400' },
  proposal: { label: 'Proposal', color: 'bg-yellow-500/20 text-yellow-400' },
  negotiation: { label: 'Negotiation', color: 'bg-orange-500/20 text-orange-400' },
  closed_won: { label: 'Closed Won', color: 'bg-green-500/20 text-green-400' },
  closed_lost: { label: 'Closed Lost', color: 'bg-red-500/20 text-red-400' },
};

export default function CRMPage() {
  const [activeTab, setActiveTab] = useState('contacts');
  const [searchQuery, setSearchQuery] = useState('');

  const totalPipeline = deals.reduce((sum, d) => sum + d.value, 0);
  const wonDeals = deals.filter((d) => d.stage === 'closed_won');
  const wonValue = wonDeals.reduce((sum, d) => sum + d.value, 0);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">CRM</h1>
          <p className="text-muted-foreground mt-1">AI-powered customer relationship management</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Plus className="h-4 w-4" />
          Add Contact
        </Button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Total Contacts</p>
                <p className="text-2xl font-bold">{contacts.length}</p>
              </div>
              <Users className="h-8 w-8 text-omnia-400" />
            </div>
          </CardContent>
        </Card>
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Pipeline Value</p>
                <p className="text-2xl font-bold">${(totalPipeline / 1000).toFixed(0)}k</p>
              </div>
              <DollarSign className="h-8 w-8 text-green-400" />
            </div>
          </CardContent>
        </Card>
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Won Deals</p>
                <p className="text-2xl font-bold">${(wonValue / 1000).toFixed(0)}k</p>
              </div>
              <TrendingUp className="h-8 w-8 text-green-400" />
            </div>
          </CardContent>
        </Card>
        <Card className="bg-card/50 border-border/50">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-muted-foreground">Win Rate</p>
                <p className="text-2xl font-bold">{((wonDeals.length / deals.length) * 100).toFixed(0)}%</p>
              </div>
              <TrendingUp className="h-8 w-8 text-omnia-400" />
            </div>
          </CardContent>
        </Card>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="bg-card border">
          <TabsTrigger value="contacts">Contacts</TabsTrigger>
          <TabsTrigger value="deals">Deals</TabsTrigger>
          <TabsTrigger value="pipeline">Pipeline</TabsTrigger>
        </TabsList>

        <div className="mt-4">
          <div className="relative max-w-md mb-4">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>

          {activeTab === 'contacts' && (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {contacts.map((contact, index) => (
                <motion.div
                  key={contact.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.05 }}
                >
                  <Card className="bg-card/50 border-border/50 hover:border-omnia-500/20 transition-colors">
                    <CardContent className="p-5">
                      <div className="flex items-start justify-between mb-4">
                        <Avatar className="h-12 w-12">
                          <AvatarFallback className="bg-omnia-500/20 text-omnia-400 text-lg">
                            {contact.name.split(' ').map((n) => n[0]).join('')}
                          </AvatarFallback>
                        </Avatar>
                        <div className="flex gap-0.5">
                          {Array.from({ length: 5 }).map((_, i) => (
                            <Star
                              key={i}
                              className={cn(
                                'h-3 w-3',
                                i < contact.rating ? 'text-yellow-500 fill-yellow-500' : 'text-muted-foreground'
                              )}
                            />
                          ))}
                        </div>
                      </div>

                      <h3 className="font-semibold">{contact.name}</h3>
                      <p className="text-xs text-muted-foreground">{contact.title} at {contact.company}</p>

                      <div className="mt-4 space-y-2">
                        <div className="flex items-center gap-2 text-xs text-muted-foreground">
                          <Mail className="h-3 w-3" />
                          {contact.email}
                        </div>
                        <div className="flex items-center gap-2 text-xs text-muted-foreground">
                          <Phone className="h-3 w-3" />
                          {contact.phone}
                        </div>
                      </div>

                      <div className="flex items-center justify-between mt-4 pt-4 border-t border-border/50">
                        <Badge variant={contact.status === 'customer' ? 'success' : 'secondary'} className="text-[10px]">
                          {contact.status}
                        </Badge>
                        <span className="text-sm font-semibold">${contact.value.toLocaleString()}</span>
                      </div>
                    </CardContent>
                  </Card>
                </motion.div>
              ))}
            </div>
          )}

          {activeTab === 'deals' && (
            <div className="space-y-3">
              {deals.map((deal, index) => {
                const stage = stageConfig[deal.stage];
                return (
                  <motion.div
                    key={deal.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                  >
                    <Card className="bg-card/50 border-border/50">
                      <CardContent className="p-4">
                        <div className="flex items-center gap-4">
                          <div className={cn('w-10 h-10 rounded-lg flex items-center justify-center', stage.color)}>
                            <DollarSign className="h-5 w-5" />
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center justify-between">
                              <h3 className="font-semibold text-sm">{deal.name}</h3>
                              <span className="text-sm font-bold">${deal.value.toLocaleString()}</span>
                            </div>
                            <div className="flex items-center gap-3 mt-1">
                              <span className="text-xs text-muted-foreground">{deal.company}</span>
                              <Badge variant="outline" className={cn('text-[10px] h-4', stage.color)}>
                                {stage.label}
                              </Badge>
                              <span className="text-xs text-muted-foreground">{deal.probability}% probability</span>
                            </div>
                            <div className="mt-2">
                              <Progress value={deal.probability} className="h-1.5" />
                            </div>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>
                );
              })}
            </div>
          )}

          {activeTab === 'pipeline' && (
            <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
              {Object.entries(stageConfig).map(([key, config]) => {
                const stageDeals = deals.filter((d) => d.stage === key);
                const stageValue = stageDeals.reduce((sum, d) => sum + d.value, 0);

                return (
                  <div key={key} className="space-y-3">
                    <div className={cn('p-3 rounded-lg', config.color)}>
                      <p className="text-sm font-semibold">{config.label}</p>
                      <p className="text-xs opacity-80">{stageDeals.length} deals · ${(stageValue / 1000).toFixed(0)}k</p>
                    </div>
                    {stageDeals.map((deal) => (
                      <Card key={deal.id} className="bg-card/50 border-border/50">
                        <CardContent className="p-3">
                          <p className="text-sm font-medium">{deal.name}</p>
                          <p className="text-xs text-muted-foreground">{deal.company}</p>
                          <p className="text-sm font-bold mt-2">${deal.value.toLocaleString()}</p>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </Tabs>
    </div>
  );
}
