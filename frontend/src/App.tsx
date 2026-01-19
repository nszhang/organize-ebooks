import { useState, useEffect, useCallback } from 'react';
import ControlPanel from './components/ControlPanel';
import LogDisplay from './components/LogDisplay';
import StatsDashboard from './components/StatsDashboard';
import DirectoryTree from './components/DirectoryTree';
import DirectorySelector from './components/DirectorySelector';
import type { LogEntry, OrganizationStats, ProcessStatus, DirectoryNode } from './types';
import { BookOpen, Database, Cpu } from 'lucide-react';

const API_BASE = '/api';
const WS_URL = (window.location.protocol === 'https:' ? 'wss:' : 'ws:') + '//' + window.location.host + '/ws';

function App() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [stats, setStats] = useState<OrganizationStats | null>(null);
  const [status, setStatus] = useState<ProcessStatus | null>(null);
  const [directoryStructure, setDirectoryStructure] = useState<DirectoryNode | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [_ws, setWs] = useState<WebSocket | null>(null);

  // Initialize WebSocket connection
  useEffect(() => {
    const websocket = new WebSocket(WS_URL);

    websocket.onopen = () => {
      console.log('WebSocket connected');
      setIsConnected(true);
    };

    websocket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === 'log') {
          // Use the level from backend, default to 'log' for info/debug
          const logType = data.level === 'error' ? 'error' :
                         data.level === 'warning' ? 'warning' : 'log';
          setLogs(prev => [...prev, {
            type: logType,
            message: data.message,
            timestamp: data.timestamp
          }]);
        }
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    websocket.onclose = () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);
      // Attempt to reconnect after 3 seconds
      setTimeout(() => {
        setWs(new WebSocket(WS_URL));
      }, 3000);
    };

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    setWs(websocket);

    return () => {
      websocket.close();
    };
  }, []);

  // Fetch initial data
  useEffect(() => {
    fetchStatus();
    fetchStats();
    fetchDirectoryStructure();
  }, []);

  const fetchStatus = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE}/status`);
      const data = await response.json();
      setStatus(data);
      setIsProcessing(data.isRunning);
    } catch (error) {
      console.error('Error fetching status:', error);
    }
  }, []);

  const fetchStats = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE}/stats`);
      const data = await response.json();
      setStats(data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  }, []);

  const fetchDirectoryStructure = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE}/directory-structure`);
      const data = await response.json();
      setDirectoryStructure(data);
    } catch (error) {
      console.error('Error fetching directory structure:', error);
    }
  }, []);

  const handleOrganize = useCallback(async (dryRun: boolean) => {
    setIsProcessing(true);
    setLogs(prev => [...prev, {
      type: 'log',
      message: `Starting organization${dryRun ? ' (dry run)' : ''}...`,
      timestamp: new Date().toISOString()
    }]);

    try {
      const response = await fetch(`${API_BASE}/organize`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dryRun })
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
        throw new Error(errorData.error || `HTTP ${response.status}`);
      }

      const result = await response.json();

      setLogs(prev => [...prev, {
        type: result.success ? 'log' : 'error',
        message: `Organization ${dryRun ? 'preview' : 'completed'} with exit code ${result.exitCode}`,
        timestamp: new Date().toISOString()
      }]);

      // Refresh data
      fetchStatus();
      fetchStats();
      fetchDirectoryStructure();
    } catch (error) {
      console.error('Error starting organization:', error);
      setLogs(prev => [...prev, {
        type: 'error',
        message: `Failed to start organization: ${error instanceof Error ? error.message : String(error)}`,
        timestamp: new Date().toISOString()
      }]);
    } finally {
      setIsProcessing(false);
    }
  }, [fetchStatus, fetchStats, fetchDirectoryStructure]);

  const handleReprocess = useCallback(async (dryRun: boolean, limit?: number) => {
    setIsProcessing(true);
    setLogs(prev => [...prev, {
      type: 'log',
      message: `Starting reprocess${dryRun ? ' (dry run)' : ''}${limit ? ` with limit ${limit}` : ''}...`,
      timestamp: new Date().toISOString()
    }]);

    try {
      const response = await fetch(`${API_BASE}/reprocess-unknown`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dryRun, limit })
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));
        throw new Error(errorData.error || `HTTP ${response.status}`);
      }

      const result = await response.json();

      setLogs(prev => [...prev, {
        type: result.success ? 'log' : 'error',
        message: `Reprocess ${dryRun ? 'preview' : 'completed'} with exit code ${result.exitCode}`,
        timestamp: new Date().toISOString()
      }]);

      // Refresh data
      fetchStatus();
      fetchStats();
      fetchDirectoryStructure();
    } catch (error) {
      console.error('Error starting reprocess:', error);
      setLogs(prev => [...prev, {
        type: 'error',
        message: `Failed to start reprocess: ${error instanceof Error ? error.message : String(error)}`,
        timestamp: new Date().toISOString()
      }]);
    } finally {
      setIsProcessing(false);
    }
  }, [fetchStatus, fetchStats, fetchDirectoryStructure]);

  const handleClearLogs = useCallback(() => {
    setLogs([]);
  }, []);

  const handleDownloadLogs = useCallback(() => {
    const logText = logs.map(log =>
      `[${new Date(log.timestamp).toISOString()}] ${log.type.toUpperCase()}: ${log.message}`
    ).join('\n');

    const blob = new Blob([logText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `book-organizer-logs-${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [logs]);

  const handleDirectoriesChange = useCallback(() => {
    // Refresh data when directories change
    fetchStatus();
    fetchStats();
    fetchDirectoryStructure();
  }, [fetchStatus, fetchStats, fetchDirectoryStructure]);

  return (
    <div className="min-h-screen bg-gray-900 text-white p-4 md:p-8">
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <BookOpen className="w-10 h-10 text-blue-400 mr-4" />
            <div>
              <h1 className="text-3xl font-bold">Book Organizer Dashboard</h1>
              <p className="text-gray-400">Automatically organize e-books by subject and author</p>
            </div>
          </div>
          <div className="flex items-center space-x-4">
            <div className="hidden md:flex items-center space-x-2">
              <Database className="w-5 h-5 text-green-400" />
              <span className="text-sm text-gray-300">Backend API</span>
              <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
            </div>
            <div className="hidden md:flex items-center space-x-2">
              <Cpu className="w-5 h-5 text-yellow-400" />
              <span className="text-sm text-gray-300">{isProcessing ? 'Processing' : 'Idle'}</span>
            </div>
          </div>
        </div>
      </header>

      <DirectorySelector onDirectoriesChange={handleDirectoriesChange} />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        <div className="lg:col-span-2">
          <ControlPanel
            status={status}
            onOrganize={handleOrganize}
            onReprocess={handleReprocess}
            isProcessing={isProcessing}
          />
        </div>
        <div className="lg:col-span-1">
          <StatsDashboard stats={stats} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        <div>
          <LogDisplay
            logs={logs}
            isConnected={isConnected}
            onClear={handleClearLogs}
            onDownload={handleDownloadLogs}
          />
        </div>
        <div>
          <DirectoryTree
            structure={directoryStructure}
            isLoading={false}
          />
        </div>
      </div>

      <footer className="mt-8 pt-6 border-t border-gray-800">
        <div className="flex flex-col md:flex-row justify-between items-center">
          <div className="text-gray-400 text-sm mb-4 md:mb-0">
            <p>Organizes e-books from {status?.sourceDir || '/mnt/c/Books/unprocessed'} to {status?.targetDir || '/mnt/c/Books/organized'}</p>
            <p>Supports: EPUB, PDF, MOBI, AZW3, DJVU, TXT, RAR archives</p>
          </div>
          <div className="text-sm text-gray-500">
            <p>© {new Date().getFullYear()} Book Organizer • Powered by Claude Code</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;