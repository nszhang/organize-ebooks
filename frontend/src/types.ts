export interface OrganizationStats {
  sourceDir: string;
  targetDir: string;
  subjects: Record<string, {
    authors: number;
    files: number;
  }>;
  totalFiles: number;
  unknownFiles: number;
  sourceFiles?: number;
}

export interface ProcessStatus {
  isRunning: boolean;
  sourceDir: string;
  targetDir: string;
  lastRun: {
    lastModified: string;
    fileSize: number;
  } | null;
}

export interface LogEntry {
  type: 'log' | 'error' | 'warning';
  message: string;
  timestamp: string;
}

export interface DirectoryNode {
  name: string;
  path: string;
  type: 'directory' | 'file';
  children?: DirectoryNode[];
  size?: number;
  modified?: string;
  error?: string;
}