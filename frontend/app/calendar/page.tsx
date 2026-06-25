'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  Calendar as CalendarIcon,
  ChevronLeft,
  ChevronRight,
  Clock,
  MapPin,
  Users,
  Plus,
  Video,
  Bell,
  CheckCircle2,
  Bot,
  Sparkles,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';

interface CalendarEvent {
  id: string;
  title: string;
  date: string;
  startTime: string;
  endTime: string;
  location: string;
  attendees: number;
  type: 'meeting' | 'reminder' | 'task' | 'call';
  description: string;
  isRecurring: boolean;
  aiScheduled?: boolean;
}

const events: CalendarEvent[] = [
  {
    id: '1',
    title: 'Team Standup',
    date: '2024-06-15',
    startTime: '09:00',
    endTime: '09:30',
    location: 'Zoom',
    attendees: 8,
    type: 'meeting',
    description: 'Daily team sync and progress update',
    isRecurring: true,
  },
  {
    id: '2',
    title: 'Client Call - Acme Corp',
    date: '2024-06-15',
    startTime: '11:00',
    endTime: '12:00',
    location: 'Google Meet',
    attendees: 3,
    type: 'call',
    description: 'Discuss Q3 project requirements and timeline',
    isRecurring: false,
  },
  {
    id: '3',
    title: 'Product Review',
    date: '2024-06-15',
    startTime: '14:00',
    endTime: '15:30',
    location: 'Conference Room A',
    attendees: 12,
    type: 'meeting',
    description: 'Review new features and roadmap planning',
    isRecurring: false,
    aiScheduled: true,
  },
  {
    id: '4',
    title: 'Submit Q2 Report',
    date: '2024-06-15',
    startTime: '17:00',
    endTime: '17:00',
    location: '',
    attendees: 1,
    type: 'task',
    description: 'Deadline for Q2 performance report submission',
    isRecurring: false,
  },
  {
    id: '5',
    title: 'Sprint Planning',
    date: '2024-06-16',
    startTime: '10:00',
    endTime: '12:00',
    location: 'Zoom',
    attendees: 10,
    type: 'meeting',
    description: 'Plan sprint tasks and assign to team members',
    isRecurring: true,
    aiScheduled: true,
  },
  {
    id: '6',
    title: 'Follow up with leads',
    date: '2024-06-16',
    startTime: '15:00',
    endTime: '16:00',
    location: '',
    attendees: 1,
    type: 'reminder',
    description: 'Send follow-up emails to warm leads from last week',
    isRecurring: false,
  },
];

const typeConfig = {
  meeting: { icon: Users, color: 'bg-blue-500/20 text-blue-400', label: 'Meeting' },
  call: { icon: Video, color: 'bg-purple-500/20 text-purple-400', label: 'Call' },
  task: { icon: CheckCircle2, color: 'bg-green-500/20 text-green-400', label: 'Task' },
  reminder: { icon: Bell, color: 'bg-yellow-500/20 text-yellow-400', label: 'Reminder' },
};

export default function CalendarPage() {
  const [currentDate, setCurrentDate] = useState(new Date());
  const [selectedEvent, setSelectedEvent] = useState<CalendarEvent | null>(null);

  const daysInMonth = new Date(currentDate.getFullYear(), currentDate.getMonth() + 1, 0).getDate();
  const firstDayOfMonth = new Date(currentDate.getFullYear(), currentDate.getMonth(), 1).getDay();

  const monthNames = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
  ];

  const dayNames = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

  const getEventsForDay = (day: number) => {
    const dateStr = `${currentDate.getFullYear()}-${String(currentDate.getMonth() + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
    return events.filter((e) => e.date === dateStr);
  };

  const todayEvents = events.filter(
    (e) => e.date === `${currentDate.getFullYear()}-${String(currentDate.getMonth() + 1).padStart(2, '0')}-${String(currentDate.getDate()).padStart(2, '0')}`
  );

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Calendar</h1>
          <p className="text-muted-foreground mt-1">AI-powered scheduling and reminders</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Plus className="h-4 w-4" />
          New Event
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Calendar Grid */}
        <Card className="bg-card/50 border-border/50 lg:col-span-2">
          <CardHeader className="pb-4">
            <div className="flex items-center justify-between">
              <CardTitle className="text-xl">
                {monthNames[currentDate.getMonth()]} {currentDate.getFullYear()}
              </CardTitle>
              <div className="flex gap-1">
                <Button variant="ghost" size="icon" onClick={() => setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() - 1))}>
                  <ChevronLeft className="h-5 w-5" />
                </Button>
                <Button variant="ghost" size="icon" onClick={() => setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() + 1))}>
                  <ChevronRight className="h-5 w-5" />
                </Button>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-7 gap-1">
              {dayNames.map((day) => (
                <div key={day} className="text-center text-xs font-medium text-muted-foreground py-2">
                  {day}
                </div>
              ))}
              {Array.from({ length: firstDayOfMonth }).map((_, i) => (
                <div key={`empty-${i}`} className="aspect-square" />
              ))}
              {Array.from({ length: daysInMonth }).map((_, i) => {
                const day = i + 1;
                const dayEvents = getEventsForDay(day);
                const isToday = day === new Date().getDate() && currentDate.getMonth() === new Date().getMonth();

                return (
                  <motion.div
                    key={day}
                    whileHover={{ scale: 1.05 }}
                    className={cn(
                      'aspect-square p-1 rounded-lg cursor-pointer transition-colors border',
                      isToday
                        ? 'bg-omnia-500/20 border-omnia-500/50'
                        : 'border-transparent hover:bg-accent/50'
                    )}
                    onClick={() => dayEvents.length > 0 && setSelectedEvent(dayEvents[0])}
                  >
                    <span className={cn('text-sm font-medium', isToday && 'text-omnia-400')}>
                      {day}
                    </span>
                    {dayEvents.length > 0 && (
                      <div className="flex gap-0.5 mt-1">
                        {dayEvents.slice(0, 3).map((event, idx) => {
                          const type = typeConfig[event.type];
                          return (
                            <div key={idx} className={cn('h-1.5 w-1.5 rounded-full', type.color.split(' ')[0])} />
                          );
                        })}
                        {dayEvents.length > 3 && (
                          <span className="text-[8px] text-muted-foreground">+</span>
                        )}
                      </div>
                    )}
                  </motion.div>
                );
              })}
            </div>
          </CardContent>
        </Card>

        {/* Today's Events */}
        <Card className="bg-card/50 border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Clock className="h-5 w-5 text-omnia-400" />
              Today&apos;s Schedule
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ScrollArea className="h-[400px]">
              <div className="space-y-3">
                {todayEvents.length > 0 ? (
                  todayEvents.map((event) => {
                    const type = typeConfig[event.type];
                    const TypeIcon = type.icon;

                    return (
                      <div
                        key={event.id}
                        className={cn(
                          'p-3 rounded-lg border cursor-pointer transition-colors',
                          selectedEvent?.id === event.id
                            ? 'bg-omnia-500/10 border-omnia-500/30'
                            : 'bg-accent/30 border-transparent hover:bg-accent/50'
                        )}
                        onClick={() => setSelectedEvent(event)}
                      >
                        <div className="flex items-start gap-3">
                          <div className={cn('w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0', type.color)}>
                            <TypeIcon className="h-4 w-4" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-medium truncate">{event.title}</p>
                            <div className="flex items-center gap-2 text-xs text-muted-foreground mt-1">
                              <Clock className="h-3 w-3" />
                              {event.startTime} - {event.endTime}
                            </div>
                            {event.location && (
                              <div className="flex items-center gap-1 text-xs text-muted-foreground mt-0.5">
                                <MapPin className="h-3 w-3" />
                                {event.location}
                              </div>
                            )}
                            {event.aiScheduled && (
                              <Badge variant="omnia" className="text-[10px] mt-2 gap-1">
                                <Sparkles className="h-2.5 w-2.5" />
                                AI Scheduled
                              </Badge>
                            )}
                          </div>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <CalendarIcon className="h-8 w-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No events today</p>
                  </div>
                )}
              </div>
            </ScrollArea>

            <div className="mt-4 p-4 rounded-lg bg-omnia-500/5 border border-omnia-500/10">
              <div className="flex items-center gap-2 mb-2">
                <Bot className="h-4 w-4 text-omnia-400" />
                <span className="text-sm font-medium">Calendar Agent</span>
              </div>
              <p className="text-xs text-muted-foreground">
                2 meetings rescheduled automatically to avoid conflicts.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
