'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import {
  FileText,
  Plus,
  Search,
  Folder,
  File,
  Image,
  FileSpreadsheet,
  FileCode,
  MoreHorizontal,
  Download,
  Trash2,
  Share2,
  Clock,
  Bot,
  Sparkles,
  Upload,
  Filter,
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ScrollArea } from '@/components/ui/scroll-area';
import { cn } from '@/lib/utils';

interface Document {
  id: string;
  name: string;
  type: 'pdf' | 'doc' | 'image' | 'spreadsheet' | 'code' | 'other';
  size: string;
  updatedAt: string;
  folder: string;
  aiProcessed: boolean;
}

const documents: Document[] = [
  { id: '1', name: 'Q2 Sales Report.pdf', type: 'pdf', size: '2.4 MB', updatedAt: '2 hours ago', folder: 'Reports', aiProcessed: true },
  { id: '2', name: 'Product Roadmap 2024.docx', type: 'doc', size: '1.8 MB', updatedAt: 'Yesterday', folder: 'Planning', aiProcessed: true },
  { id: '3', name: 'Team Photo.png', type: 'image', size: '4.2 MB', updatedAt: '3 days ago', folder: 'Media', aiProcessed: false },
  { id: '4', name: 'Budget Analysis.xlsx', type: 'spreadsheet', size: '856 KB', updatedAt: '1 week ago', folder: 'Finance', aiProcessed: true },
  { id: '5', name: 'API Documentation.md', type: 'code', size: '45 KB', updatedAt: '2 days ago', folder: 'Development', aiProcessed: true },
  { id: '6', name: 'Marketing Strategy.pdf', type: 'pdf', size: '3.1 MB', updatedAt: '4 days ago', folder: 'Marketing', aiProcessed: true },
  { id: '7', name: 'User Research Data.xlsx', type: 'spreadsheet', size: '1.2 MB', updatedAt: '5 days ago', folder: 'Research', aiProcessed: true },
  { id: '8', name: 'Architecture Diagram.png', type: 'image', size: '2.8 MB', updatedAt: '1 week ago', folder: 'Development', aiProcessed: false },
];

const folders = ['All', 'Reports', 'Planning', 'Finance', 'Development', 'Marketing', 'Research', 'Media'];

const typeIcons = {
  pdf: FileText,
  doc: FileText,
  image: Image,
  spreadsheet: FileSpreadsheet,
  code: FileCode,
  other: File,
};

const typeColors = {
  pdf: 'text-red-400',
  doc: 'text-blue-400',
  image: 'text-purple-400',
  spreadsheet: 'text-green-400',
  code: 'text-yellow-400',
  other: 'text-gray-400',
};

export default function DocumentsPage() {
  const [activeFolder, setActiveFolder] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  const filteredDocs = documents.filter((doc) => {
    const matchesFolder = activeFolder === 'All' || doc.folder === activeFolder;
    const matchesSearch = doc.name.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesFolder && matchesSearch;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Documents</h1>
          <p className="text-muted-foreground mt-1">AI-powered document management and knowledge base</p>
        </div>
        <Button variant="omnia" className="gap-2">
          <Upload className="h-4 w-4" />
          Upload
        </Button>
      </div>

      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search documents..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
      </div>

      <Tabs value={activeFolder} onValueChange={setActiveFolder}>
        <TabsList className="bg-card border flex-wrap h-auto">
          {folders.map((folder) => (
            <TabsTrigger key={folder} value={folder} className="text-xs">
              {folder}
            </TabsTrigger>
          ))}
        </TabsList>
      </Tabs>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {filteredDocs.map((doc, index) => {
          const Icon = typeIcons[doc.type];
          return (
            <motion.div
              key={doc.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
            >
              <Card className="bg-card/50 border-border/50 hover:border-omnia-500/20 transition-colors group cursor-pointer">
                <CardContent className="p-5">
                  <div className="flex items-start justify-between mb-4">
                    <Icon className={cn('h-10 w-10', typeColors[doc.type])} />
                    <Button variant="ghost" size="icon" className="h-8 w-8 opacity-0 group-hover:opacity-100">
                      <MoreHorizontal className="h-4 w-4" />
                    </Button>
                  </div>

                  <h3 className="font-semibold text-sm truncate">{doc.name}</h3>
                  <p className="text-xs text-muted-foreground mt-1">{doc.folder}</p>

                  <div className="flex items-center justify-between mt-4 pt-4 border-t border-border/50">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-muted-foreground">{doc.size}</span>
                      {doc.aiProcessed && (
                        <Badge variant="omnia" className="text-[10px] gap-1">
                          <Sparkles className="h-2.5 w-2.5" />
                          AI
                        </Badge>
                      )}
                    </div>
                    <span className="text-xs text-muted-foreground">{doc.updatedAt}</span>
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
