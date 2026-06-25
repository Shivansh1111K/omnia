'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Mail,
  Inbox,
  Send,
  Star,
  Trash2,
  Archive,
  Search,
  Plus,
  Paperclip,
  Reply,
  Forward,
  MoreHorizontal,
  Clock,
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
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';

interface Email {
  id: string;
  from: string;
  to: string;
  subject: string;
  preview: string;
  body: string;
  date: string;
  read: boolean;
  starred: boolean;
  folder: 'inbox' | 'sent' | 'starred' | 'trash';
  hasAttachment: boolean;
  aiGenerated?: boolean;
}

const emails: Email[] = [
  {
    id: '1',
    from: 'john.doe@acme.com',
    to: 'user@omnia.ai',
    subject: 'Q2 Sales Report - Action Required',
    preview: 'Hi, I need the Q2 sales report by EOD. Can you please prioritize this?',
    body: 'Hi there,\n\nI hope this email finds you well. I need the Q2 sales report by end of day today. Our board meeting is tomorrow and we need the latest numbers.\n\nCan you please prioritize this?\n\nThanks,\nJohn',
    date: '10:30 AM',
    read: false,
    starred: true,
    folder: 'inbox',
    hasAttachment: false,
  },
  {
    id: '2',
    from: 'sarah@techcorp.com',
    to: 'user@omnia.ai',
    subject: 'Meeting Rescheduled - Product Review',
    preview: 'The product review meeting has been moved to Thursday at 2pm.',
    body: 'Hello,\n\nThe product review meeting scheduled for tomorrow has been rescheduled to Thursday at 2:00 PM.\n\nPlease update your calendar accordingly.\n\nBest,\nSarah',
    date: '9:15 AM',
    read: true,
    starred: false,
    folder: 'inbox',
    hasAttachment: false,
  },
  {
    id: '3',
    from: 'user@omnia.ai',
    to: 'team@company.com',
    subject: 'Weekly Update - AI Automation Progress',
    preview: 'Here is the weekly update on our AI automation initiatives...',
    body: 'Team,\n\nHere is the weekly update on our AI automation initiatives. We have successfully automated 15 workflows this week...',
    date: 'Yesterday',
    read: true,
    starred: false,
    folder: 'sent',
    hasAttachment: true,
    aiGenerated: true,
  },
  {
    id: '4',
    from: 'support@omnia.ai',
    to: 'user@omnia.ai',
    subject: 'Your AI Agent Performance Report',
    preview: 'Your agents have completed 234 tasks this week with 98% success rate.',
    body: 'Hello,\n\nYour AI agents have had an excellent week! Here is your performance summary:\n\n- Tasks Completed: 234\n- Success Rate: 98%\n- Time Saved: 45 hours\n\nKeep up the great work!',
    date: 'Yesterday',
    read: true,
    starred: true,
    folder: 'inbox',
    hasAttachment: true,
  },
  {
    id: '5',
    from: 'marketing@company.com',
    to: 'user@omnia.ai',
    subject: 'Campaign Results - June 2024',
    preview: 'The June marketing campaign results are in. Open rate increased by 25%.',
    body: 'Hi,\n\nGreat news! The June marketing campaign results are excellent:\n\n- Open Rate: 45% (+25%)\n- Click Rate: 12% (+8%)\n- Conversions: 234 (+15%)\n\nLet me know if you need a detailed breakdown.',
    date: 'Jun 14',
    read: true,
    starred: false,
    folder: 'inbox',
    hasAttachment: true,
  },
];

export default function EmailPage() {
  const [activeFolder, setActiveFolder] = useState('inbox');
  const [selectedEmail, setSelectedEmail] = useState<Email | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [composeOpen, setComposeOpen] = useState(false);

  const folders = [
    { id: 'inbox', label: 'Inbox', icon: Inbox, count: 2 },
    { id: 'sent', label: 'Sent', icon: Send, count: 0 },
    { id: 'starred', label: 'Starred', icon: Star, count: 0 },
    { id: 'trash', label: 'Trash', icon: Trash2, count: 0 },
  ];

  const filteredEmails = emails.filter(
    (email) =>
      email.folder === activeFolder &&
      (email.subject.toLowerCase().includes(searchQuery.toLowerCase()) ||
        email.from.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Email</h1>
          <p className="text-muted-foreground mt-1">AI-powered email management</p>
        </div>
        <Button variant="omnia" className="gap-2" onClick={() => setComposeOpen(true)}>
          <Plus className="h-4 w-4" />
          Compose
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 h-[calc(100vh-12rem)]">
        {/* Sidebar */}
        <Card className="bg-card/50 border-border/50 lg:col-span-1">
          <CardContent className="p-4">
            <div className="relative mb-4">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search emails..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>

            <div className="space-y-1">
              {folders.map((folder) => (
                <button
                  key={folder.id}
                  onClick={() => { setActiveFolder(folder.id); setSelectedEmail(null); }}
                  className={cn(
                    'w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors',
                    activeFolder === folder.id
                      ? 'bg-omnia-500/15 text-omnia-400'
                      : 'text-muted-foreground hover:text-foreground hover:bg-accent/50'
                  )}
                >
                  <folder.icon className="h-4 w-4" />
                  <span className="flex-1 text-left">{folder.label}</span>
                  {folder.count > 0 && (
                    <Badge variant="omnia" className="text-[10px] h-5">{folder.count}</Badge>
                  )}
                </button>
              ))}
            </div>

            <div className="mt-6 p-4 rounded-lg bg-omnia-500/5 border border-omnia-500/10">
              <div className="flex items-center gap-2 mb-2">
                <Bot className="h-4 w-4 text-omnia-400" />
                <span className="text-sm font-medium">AI Assistant</span>
              </div>
              <p className="text-xs text-muted-foreground">
                Email Agent has drafted 3 responses for you today.
              </p>
            </div>
          </CardContent>
        </Card>

        {/* Email List */}
        <Card className="bg-card/50 border-border/50 lg:col-span-1 overflow-hidden">
          <ScrollArea className="h-full">
            <div className="divide-y divide-border/50">
              {filteredEmails.map((email) => (
                <div
                  key={email.id}
                  onClick={() => setSelectedEmail(email)}
                  className={cn(
                    'p-4 cursor-pointer transition-colors hover:bg-accent/30',
                    selectedEmail?.id === email.id && 'bg-accent/50',
                    !email.read && 'bg-omnia-500/5'
                  )}
                >
                  <div className="flex items-start justify-between mb-1">
                    <span className={cn('text-sm', !email.read && 'font-semibold')}>
                      {email.from.split('@')[0]}
                    </span>
                    <span className="text-xs text-muted-foreground">{email.date}</span>
                  </div>
                  <p className={cn('text-sm mb-1', !email.read && 'font-medium')}>
                    {email.starred && <Star className="h-3 w-3 inline text-yellow-500 mr-1" />}
                    {email.subject}
                  </p>
                  <p className="text-xs text-muted-foreground line-clamp-2">{email.preview}</p>
                  {email.aiGenerated && (
                    <Badge variant="omnia" className="text-[10px] mt-2 gap-1">
                      <Sparkles className="h-2.5 w-2.5" />
                      AI Generated
                    </Badge>
                  )}
                </div>
              ))}
            </div>
          </ScrollArea>
        </Card>

        {/* Email Detail */}
        <Card className="bg-card/50 border-border/50 lg:col-span-2 overflow-hidden">
          {selectedEmail ? (
            <div className="h-full flex flex-col">
              <div className="p-6 border-b border-border/50">
                <div className="flex items-start justify-between mb-4">
                  <h2 className="text-xl font-semibold">{selectedEmail.subject}</h2>
                  <div className="flex gap-1">
                    <Button variant="ghost" size="icon" className="h-8 w-8">
                      <Reply className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="icon" className="h-8 w-8">
                      <Forward className="h-4 w-4" />
                    </Button>
                    <Button variant="ghost" size="icon" className="h-8 w-8">
                      <MoreHorizontal className="h-4 w-4" />
                    </Button>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <Avatar className="h-10 w-10">
                    <AvatarFallback className="bg-omnia-500/20 text-omnia-400">
                      {selectedEmail.from[0].toUpperCase()}
                    </AvatarFallback>
                  </Avatar>
                  <div>
                    <p className="text-sm font-medium">{selectedEmail.from}</p>
                    <p className="text-xs text-muted-foreground">To: {selectedEmail.to}</p>
                  </div>
                  <span className="ml-auto text-xs text-muted-foreground">{selectedEmail.date}</span>
                </div>
              </div>

              <ScrollArea className="flex-1 p-6">
                <div className="prose prose-sm dark:prose-invert max-w-none">
                  {selectedEmail.body.split('\n').map((line, i) => (
                    <p key={i} className="mb-2">{line}</p>
                  ))}
                </div>

                {selectedEmail.hasAttachment && (
                  <div className="mt-6 p-4 rounded-lg bg-accent/30 border border-dashed border-border">
                    <div className="flex items-center gap-3">
                      <Paperclip className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="text-sm font-medium">Attachment</p>
                        <p className="text-xs text-muted-foreground">Click to download</p>
                      </div>
                    </div>
                  </div>
                )}
              </ScrollArea>

              <div className="p-4 border-t border-border/50">
                <div className="flex gap-2">
                  <Button variant="outline" className="gap-2">
                    <Reply className="h-4 w-4" />
                    Reply
                  </Button>
                  <Button variant="outline" className="gap-2">
                    <Forward className="h-4 w-4" />
                    Forward
                  </Button>
                  <Button variant="omnia" className="gap-2 ml-auto">
                    <Sparkles className="h-4 w-4" />
                    AI Reply
                  </Button>
                </div>
              </div>
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-muted-foreground">
              <div className="text-center">
                <Mail className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Select an email to view</p>
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
