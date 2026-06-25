'use client';

import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Send,
  Mic,
  Paperclip,
  MoreVertical,
  Phone,
  Video,
  Smile,
  ChevronDown,
  Sparkles,
  Bot,
  User,
  Loader2,
  WifiOff,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { useAppStore } from '@/lib/store';
import { useVoice } from '@/lib/hooks/useVoice';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  error?: boolean;
}

const initialMessages: Message[] = [
  {
    id: '1',
    role: 'assistant',
    content: "Hello! I'm OMNIA, your AI workforce platform. What would you like to accomplish today?",
    timestamp: new Date().toISOString(),
  },
];

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [hasError, setHasError] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const { transcript, isSupported, startListening, stopListening } = useVoice();
  const { isListening } = useAppStore();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (transcript) {
      setInput(transcript);
    }
  }, [transcript]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input.trim(),
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    setHasError(false);

    // Simulate API call - replace with actual API integration
    setTimeout(() => {
      // Simulate occasional network error for demo
      if (Math.random() > 0.9) {
        const errorMessage: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: 'Network error. Check your connection or CORS settings.',
          timestamp: new Date().toISOString(),
          error: true,
        };
        setMessages((prev) => [...prev, errorMessage]);
        setHasError(true);
      } else {
        const responses = [
          "I'll help you with that right away. Let me process your request.",
          "Great question! Here's what I found based on your query.",
          "I'm on it. Let me coordinate with the relevant agents to get this done.",
          "Understood. I'll create a task and assign it to the appropriate agent.",
          "Processing your request now. This might take a moment depending on the complexity.",
        ];
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: responses[Math.floor(Math.random() * responses.length)],
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, assistantMessage]);
      }
      setIsLoading(false);
    }, 1500);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleVoiceToggle = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening();
    }
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] -mx-6 -mt-6">
      {/* Chat Area */}
      <div className="flex-1 flex flex-col bg-background">
        {/* Chat Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-border bg-card/50 backdrop-blur-sm">
          <div className="flex items-center gap-3">
            <div className="relative">
              <Avatar className="h-10 w-10 bg-omnia-500/20">
                <AvatarFallback className="bg-omnia-500 text-white font-bold">
                  N
                </AvatarFallback>
              </Avatar>
              <div className="absolute -bottom-0.5 -right-0.5 w-3 h-3 rounded-full bg-green-500 border-2 border-background" />
            </div>
            <div>
              <h2 className="font-semibold">OMNIA Assistant</h2>
              <div className="flex items-center gap-2">
                <Badge variant="omnia" className="text-[10px] h-4">
                  <Sparkles className="h-2.5 w-2.5 mr-1" />
                  AI Active
                </Badge>
                <span className="text-xs text-muted-foreground">5 agents online</span>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="icon" className="text-muted-foreground hover:text-foreground">
              <Phone className="h-5 w-5" />
            </Button>
            <Button variant="ghost" size="icon" className="text-muted-foreground hover:text-foreground">
              <Video className="h-5 w-5" />
            </Button>
            <Button variant="ghost" size="icon" className="text-muted-foreground hover:text-foreground">
              <MoreVertical className="h-5 w-5" />
            </Button>
          </div>
        </div>

        {/* Messages */}
        <ScrollArea className="flex-1 px-6 py-4">
          <div className="space-y-6 max-w-3xl mx-auto">
            <AnimatePresence>
              {messages.map((message, index) => (
                <motion.div
                  key={message.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className={cn(
                    'flex gap-3',
                    message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
                  )}
                >
                  {/* Avatar */}
                  <div className="flex-shrink-0">
                    {message.role === 'assistant' ? (
                      <Avatar className="h-8 w-8 bg-omnia-500/20">
                        <AvatarFallback className="bg-omnia-500 text-white text-xs font-bold">
                          N
                        </AvatarFallback>
                      </Avatar>
                    ) : (
                      <Avatar className="h-8 w-8 bg-muted">
                        <AvatarFallback className="bg-omnia-100 text-omnia-700 text-xs font-bold">
                          U
                        </AvatarFallback>
                      </Avatar>
                    )}
                  </div>

                  {/* Message Bubble */}
                  <div
                    className={cn(
                      'max-w-[80%] px-4 py-3 rounded-2xl text-sm leading-relaxed',
                      message.role === 'user'
                        ? 'bg-omnia-500 text-white rounded-br-md'
                        : message.error
                        ? 'bg-destructive/10 text-destructive border border-destructive/20 rounded-bl-md'
                        : 'bg-card border border-border rounded-bl-md'
                    )}
                  >
                    {message.error && (
                      <div className="flex items-center gap-2 mb-1">
                        <WifiOff className="h-4 w-4" />
                        <span className="font-semibold">Error</span>
                      </div>
                    )}
                    {message.content}
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>

            {/* Typing Indicator */}
            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex gap-3"
              >
                <Avatar className="h-8 w-8 bg-omnia-500/20">
                  <AvatarFallback className="bg-omnia-500 text-white text-xs font-bold">
                    N
                  </AvatarFallback>
                </Avatar>
                <div className="bg-card border border-border rounded-2xl rounded-bl-md px-4 py-3">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 rounded-full bg-muted-foreground/50 animate-typing" />
                    <div className="w-2 h-2 rounded-full bg-muted-foreground/50 animate-typing" style={{ animationDelay: '0.2s' }} />
                    <div className="w-2 h-2 rounded-full bg-muted-foreground/50 animate-typing" style={{ animationDelay: '0.4s' }} />
                  </div>
                </div>
              </motion.div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </ScrollArea>

        {/* Input Area */}
        <div className="px-6 py-4 border-t border-border bg-card/50 backdrop-blur-sm">
          <div className="max-w-3xl mx-auto">
            <div className="relative flex items-end gap-2 bg-card border border-border rounded-2xl p-2 focus-within:border-omnia-500/50 focus-within:ring-1 focus-within:ring-omnia-500/20 transition-all">
              {/* Attach Button */}
              <Button
                variant="ghost"
                size="icon"
                className="h-9 w-9 rounded-xl text-muted-foreground hover:text-foreground flex-shrink-0"
              >
                <Paperclip className="h-5 w-5" />
              </Button>

              {/* Text Input */}
              <Input
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Message OMNIA... (e.g. 'Schedule a meeting tomorrow at 3pm')"
                className="flex-1 border-0 bg-transparent focus-visible:ring-0 focus-visible:ring-offset-0 px-0 py-2 text-sm min-h-[40px] resize-none"
              />

              {/* Emoji Button */}
              <Button
                variant="ghost"
                size="icon"
                className="h-9 w-9 rounded-xl text-muted-foreground hover:text-foreground flex-shrink-0"
              >
                <Smile className="h-5 w-5" />
              </Button>

              {/* Voice Button */}
              <Button
                variant="ghost"
                size="icon"
                onClick={handleVoiceToggle}
                className={cn(
                  'h-9 w-9 rounded-xl flex-shrink-0 transition-colors',
                  isListening
                    ? 'bg-red-500/20 text-red-500 hover:bg-red-500/30'
                    : 'text-muted-foreground hover:text-foreground'
                )}
              >
                {isListening ? (
                  <div className="voice-wave h-5">
                    {[...Array(5)].map((_, i) => (
                      <div key={i} className="voice-wave-bar" style={{ height: `${40 + Math.random() * 60}%` }} />
                    ))}
                  </div>
                ) : (
                  <Mic className="h-5 w-5" />
                )}
              </Button>

              {/* Send Button */}
              <Button
                onClick={handleSend}
                disabled={!input.trim() || isLoading}
                className={cn(
                  'h-9 w-9 rounded-xl p-0 flex-shrink-0 transition-all',
                  input.trim()
                    ? 'bg-omnia-500 hover:bg-omnia-600 text-white'
                    : 'bg-muted text-muted-foreground'
                )}
              >
                <Send className="h-4 w-4" />
              </Button>
            </div>
            <p className="text-[10px] text-muted-foreground/60 text-center mt-2">
              OMNIA can make mistakes. Consider checking important information.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
