'use client';

import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  Settings,
  MessageSquare,
  Sparkles,
  Zap,
  Languages,
  Sliders,
  Radio,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Switch } from '@/components/ui/switch';
import { cn } from '@/lib/utils';
import { useAppStore } from '@/lib/store';
import { useVoice } from '@/lib/hooks/useVoice';

export default function VoicePage() {
  const { isVoiceActive, isListening, isSpeaking, setVoiceState } = useAppStore();
  const { transcript, isSupported, startListening, stopListening, speak, stopSpeaking } = useVoice();
  const [volume, setVolume] = useState(80);
  const [speed, setSpeed] = useState(1);
  const [wakeWord, setWakeWord] = useState(true);
  const [language, setLanguage] = useState('en-US');
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const animationRef = useRef<number>();

  // Visualizer animation
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const bars = 64;
    const barWidth = canvas.width / bars;

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      for (let i = 0; i < bars; i++) {
        const height = isListening || isSpeaking
          ? Math.random() * canvas.height * 0.8 + canvas.height * 0.1
          : 5;

        const x = i * barWidth;
        const y = (canvas.height - height) / 2;

        const gradient = ctx.createLinearGradient(0, y, 0, y + height);
        gradient.addColorStop(0, 'rgba(16, 185, 129, 0.1)');
        gradient.addColorStop(0.5, 'rgba(16, 185, 129, 0.8)');
        gradient.addColorStop(1, 'rgba(16, 185, 129, 0.1)');

        ctx.fillStyle = gradient;
        ctx.fillRect(x + 1, y, barWidth - 2, height);
      }

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [isListening, isSpeaking]);

  const handleToggleListening = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening();
    }
  };

  const languages = [
    { code: 'en-US', name: 'English (US)' },
    { code: 'en-GB', name: 'English (UK)' },
    { code: 'es-ES', name: 'Spanish' },
    { code: 'fr-FR', name: 'French' },
    { code: 'de-DE', name: 'German' },
    { code: 'hi-IN', name: 'Hindi' },
    { code: 'ja-JP', name: 'Japanese' },
    { code: 'zh-CN', name: 'Chinese' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Voice Assistant</h1>
          <p className="text-muted-foreground mt-1">Control omnia with your voice</p>
        </div>
        <Badge variant="omnia" className="gap-1">
          <Radio className="h-3 w-3 animate-pulse" />
          {isListening ? 'Listening...' : isSpeaking ? 'Speaking...' : 'Ready'}
        </Badge>
      </div>

      {/* Voice Visualizer */}
      <Card className="bg-gradient-to-b from-omnia-950/30 to-background border-omnia-500/20 overflow-hidden">
        <CardContent className="p-8">
          <div className="flex flex-col items-center">
            <canvas
              ref={canvasRef}
              width={600}
              height={120}
              className="w-full max-w-2xl mb-8"
            />

            {/* Main Voice Button */}
            <div className="relative">
              <motion.button
                onClick={handleToggleListening}
                className={cn(
                  'relative w-24 h-24 rounded-full flex items-center justify-center transition-all duration-300',
                  isListening
                    ? 'bg-red-500 hover:bg-red-600 shadow-lg shadow-red-500/30'
                    : 'bg-omnia-500 hover:bg-omnia-600 shadow-lg shadow-omnia-500/30'
                )}
                whileTap={{ scale: 0.95 }}
              >
                {isListening ? (
                  <MicOff className="h-10 w-10 text-white" />
                ) : (
                  <Mic className="h-10 w-10 text-white" />
                )}
              </motion.button>

              {/* Pulse rings when listening */}
              {isListening && (
                <>
                  <div className="absolute inset-0 rounded-full bg-omnia-500/20 animate-pulse-ring" />
                  <div className="absolute inset-0 rounded-full bg-omnia-500/10 animate-pulse-ring" style={{ animationDelay: '0.5s' }} />
                </>
              )}
            </div>

            <p className="mt-4 text-sm text-muted-foreground">
              {isListening ? 'Listening... Click to stop' : 'Click and hold to speak'}
            </p>

            {/* Transcript Display */}
            <AnimatePresence>
              {transcript && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="mt-6 max-w-lg w-full"
                >
                  <Card className="bg-card/80 border-border/50">
                    <CardContent className="p-4">
                      <p className="text-sm text-center">{transcript}</p>
                    </CardContent>
                  </Card>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </CardContent>
      </Card>

      {/* Voice Settings */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="bg-card/50 border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Sliders className="h-5 w-5 text-omnia-400" />
              Voice Settings
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium">Volume</label>
                <span className="text-sm text-muted-foreground">{volume}%</span>
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-sm font-medium">Speech Speed</label>
                <span className="text-sm text-muted-foreground">{speed}x</span>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Zap className="h-4 w-4 text-omnia-400" />
                <span className="text-sm font-medium">Wake Word ("Hey omnia")</span>
              </div>
              <Switch checked={wakeWord} onCheckedChange={setWakeWord} />
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Volume2 className="h-4 w-4 text-omnia-400" />
                <span className="text-sm font-medium">Voice Feedback</span>
              </div>
              <Switch defaultChecked />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-card/50 border-border/50">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-lg">
              <Languages className="h-5 w-5 text-omnia-400" />
              Language & Region
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <label className="text-sm font-medium">Recognition Language</label>
              <div className="grid grid-cols-2 gap-2">
                {languages.map((lang) => (
                  <Button
                    key={lang.code}
                    variant={language === lang.code ? 'omnia' : 'outline'}
                    size="sm"
                    onClick={() => setLanguage(lang.code)}
                    className="justify-start text-xs"
                  >
                    {lang.name}
                  </Button>
                ))}
              </div>
            </div>

            <div className="mt-6 p-4 rounded-lg bg-omnia-500/5 border border-omnia-500/10">
              <div className="flex items-center gap-2 mb-2">
                <Sparkles className="h-4 w-4 text-omnia-400" />
                <span className="text-sm font-medium">Voice Commands</span>
              </div>
              <ul className="text-xs text-muted-foreground space-y-1">
                <li>• "Hey omnia, schedule a meeting tomorrow at 3pm"</li>
                <li>• "Hey omnia, send an email to John"</li>
                <li>• "Hey omnia, create a task for research"</li>
                <li>• "Hey omnia, what's on my calendar today?"</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
