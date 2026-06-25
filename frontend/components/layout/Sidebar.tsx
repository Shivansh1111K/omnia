'use client';

import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  MessageSquare,
  Bot,
  CheckSquare,
  Mic,
  Mail,
  Calendar,
  Users,
  BarChart3,
  Brain,
  Globe,
  FileText,
  Settings,
  ChevronLeft,
  ChevronRight,
  Sparkles,
  Zap,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useAppStore } from '@/lib/store';
import { Badge } from '@/components/ui/badge';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip';

interface NavItem {
  label: string;
  icon: React.ElementType;
  href: string;
  badge?: number;
  section?: string;
}

const mainNavItems: NavItem[] = [
  { label: 'Dashboard', icon: LayoutDashboard, href: '/dashboard' },
  { label: 'Chat', icon: MessageSquare, href: '/chat', badge: 3 },
  { label: 'Agents', icon: Bot, href: '/agents' },
  { label: 'Tasks', icon: CheckSquare, href: '/tasks' },
  { label: 'Voice', icon: Mic, href: '/voice' },
];

const workspaceNavItems: NavItem[] = [
  { label: 'Email', icon: Mail, href: '/email' },
  { label: 'Calendar', icon: Calendar, href: '/calendar' },
  { label: 'CRM', icon: Users, href: '/crm' },
  { label: 'Analytics', icon: BarChart3, href: '/analytics' },
  { label: 'Memory', icon: Brain, href: '/memory' },
  { label: 'Browser Auto', icon: Globe, href: '/browser-auto' },
  { label: 'Documents', icon: FileText, href: '/documents' },
];

const systemNavItems: NavItem[] = [
  { label: 'Settings', icon: Settings, href: '/settings' },
];

function NavLink({ item, collapsed }: { item: NavItem; collapsed: boolean }) {
  const pathname = usePathname();
  const isActive = pathname === item.href || pathname?.startsWith(`${item.href}/`);

  const linkContent = (
    <Link
      href={item.href}
      className={cn(
        'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all duration-200 group relative',
        isActive
          ? 'bg-omnia-500/15 text-omnia-400 border border-omnia-500/20'
          : 'text-muted-foreground hover:text-foreground hover:bg-accent/50'
      )}
    >
      <item.icon className={cn('h-5 w-5 flex-shrink-0', isActive && 'text-omnia-400')} />
      {!collapsed && (
        <>
          <span className="flex-1">{item.label}</span>
          {item.badge && (
            <Badge variant="omnia" className="h-5 min-w-[20px] px-1.5 text-[10px]">
              {item.badge}
            </Badge>
          )}
        </>
      )}
      {isActive && !collapsed && (
        <motion.div
          layoutId="activeNav"
          className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-6 bg-omnia-500 rounded-r-full"
          transition={{ type: 'spring', stiffness: 300, damping: 30 }}
        />
      )}
    </Link>
  );

  if (collapsed) {
    return (
      <TooltipProvider delayDuration={0}>
        <Tooltip>
          <TooltipTrigger asChild>{linkContent}</TooltipTrigger>
          <TooltipContent side="right" className="flex items-center gap-2">
            {item.label}
            {item.badge && (
              <Badge variant="omnia" className="h-4 min-w-[16px] px-1 text-[10px]">
                {item.badge}
              </Badge>
            )}
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>
    );
  }

  return linkContent;
}

function SectionLabel({ label, collapsed }: { label: string; collapsed: boolean }) {
  if (collapsed) return null;
  return (
    <div className="px-3 py-2 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground/60">
      {label}
    </div>
  );
}

export default function Sidebar() {
  const { sidebarCollapsed, toggleSidebar } = useAppStore();
  const [hovered, setHovered] = useState(false);

  const shouldExpand = !sidebarCollapsed || hovered;

  return (
    <motion.aside
      className={cn(
        'fixed left-0 top-0 z-40 h-screen bg-card/95 backdrop-blur-xl border-r border-border flex flex-col',
        sidebarCollapsed ? 'w-[70px]' : 'w-[260px]'
      )}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      animate={{ width: shouldExpand ? 260 : 70 }}
      transition={{ type: 'spring', stiffness: 300, damping: 30 }}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-4 border-b border-border/50">
        <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-gradient-to-br from-omnia-400 to-omnia-600 shadow-lg shadow-omnia-500/20 flex-shrink-0">
          <Sparkles className="h-5 w-5 text-white" />
        </div>
        <AnimatePresence>
          {shouldExpand && (
            <motion.div
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -10 }}
              className="flex items-center gap-2"
            >
              <span className="text-lg font-bold gradient-text">OMNIA</span>
              <Zap className="h-4 w-4 text-omnia-400" />
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Navigation */}
      <div className="flex-1 overflow-y-auto py-3 px-2 space-y-1">
        {mainNavItems.map((item) => (
          <NavLink key={item.href} item={item} collapsed={!shouldExpand} />
        ))}

        <SectionLabel label="Workspace" collapsed={!shouldExpand} />
        {workspaceNavItems.map((item) => (
          <NavLink key={item.href} item={item} collapsed={!shouldExpand} />
        ))}

        <SectionLabel label="System" collapsed={!shouldExpand} />
        {systemNavItems.map((item) => (
          <NavLink key={item.href} item={item} collapsed={!shouldExpand} />
        ))}
      </div>

      {/* Collapse Button */}
      <div className="p-3 border-t border-border/50">
        <button
          onClick={toggleSidebar}
          className="flex items-center justify-center w-full py-2 rounded-lg text-muted-foreground hover:text-foreground hover:bg-accent/50 transition-colors"
        >
          {shouldExpand ? (
            <ChevronLeft className="h-5 w-5" />
          ) : (
            <ChevronRight className="h-5 w-5" />
          )}
        </button>
      </div>
    </motion.aside>
  );
}
