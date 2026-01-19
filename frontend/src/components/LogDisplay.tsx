import { useState, useEffect, useRef } from 'react';
import { Terminal, Download, Trash2, AlertCircle, Info } from 'lucide-react';
import type { LogEntry } from '../types';

interface LogDisplayProps {
  logs: LogEntry[];
  isConnected: boolean;
  onClear: () => void;
  onDownload: () => void;
}

export default function LogDisplay({
  logs,
  isConnected,
  onClear,
  onDownload
}: LogDisplayProps) {
  const [autoScroll, setAutoScroll] = useState(true);
  const logContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (autoScroll && logContainerRef.current) {
      logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
    }
  }, [logs, autoScroll]);

  const getLogLevel = (message: string) => {
    const lowerMessage = message.toLowerCase();
    if (lowerMessage.includes('error') || lowerMessage.includes('failed') || lowerMessage.includes('warning')) {
      return 'error';
    } else if (lowerMessage.includes('info') || lowerMessage.includes('processing')) {
      return 'info';
    } else {
      return 'default';
    }
  };

  const formatLogMessage = (message: string) => {
    // Remove timestamps for cleaner display
    return message.replace(/^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} - /, '');
  };

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          <Terminal className="w-6 h-6 text-green-400 mr-3" />
          <h2 className="text-2xl font-bold text-white">Real-time Logs</h2>
        </div>
        <div className="flex items-center space-x-4">
          <div className="flex items-center">
            <div className={`w-3 h-3 rounded-full mr-2 ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
            <span className="text-sm text-gray-300">
              {isConnected ? 'Connected' : 'Disconnected'}
            </span>
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={onDownload}
              className="p-2 text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition"
              title="Download logs"
            >
              <Download className="w-5 h-5" />
            </button>
            <button
              onClick={onClear}
              className="p-2 text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition"
              title="Clear logs"
            >
              <Trash2 className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>

      <div className="mb-4">
        <label className="flex items-center space-x-3 cursor-pointer">
          <input
            type="checkbox"
            checked={autoScroll}
            onChange={(e) => setAutoScroll(e.target.checked)}
            className="w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
          />
          <span className="text-gray-300">Auto-scroll to bottom</span>
        </label>
      </div>

      <div
        ref={logContainerRef}
        className="bg-black rounded-lg p-4 font-mono text-sm h-96 overflow-y-auto"
      >
        {logs.length === 0 ? (
          <div className="text-gray-500 italic text-center py-8">
            No logs yet. Start a process to see real-time output.
          </div>
        ) : (
          logs.map((log, index) => {
            const level = getLogLevel(log.message);
            return (
              <div
                key={index}
                className={`py-1 border-l-4 pl-3 mb-1 ${level === 'error' ? 'border-red-500 bg-red-900/20' : level === 'info' ? 'border-blue-500 bg-blue-900/20' : 'border-gray-700'}`}
              >
                <div className="flex items-start">
                  {level === 'error' ? (
                    <AlertCircle className="w-4 h-4 text-red-400 mr-2 mt-0.5 flex-shrink-0" />
                  ) : level === 'info' ? (
                    <Info className="w-4 h-4 text-blue-400 mr-2 mt-0.5 flex-shrink-0" />
                  ) : null}
                  <div className="flex-1">
                    <div className="text-gray-400 text-xs mb-1">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </div>
                    <div className={`${level === 'error' ? 'text-red-300' : level === 'info' ? 'text-blue-300' : 'text-gray-300'}`}>
                      {formatLogMessage(log.message)}
                    </div>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>

      <div className="mt-4 grid grid-cols-3 gap-4">
        <div className="bg-gray-900 p-3 rounded-lg">
          <div className="text-sm text-gray-400">Total Logs</div>
          <div className="text-2xl font-bold text-white">{logs.length}</div>
        </div>
        <div className="bg-gray-900 p-3 rounded-lg">
          <div className="text-sm text-gray-400">Errors</div>
          <div className="text-2xl font-bold text-red-400">
            {logs.filter(log => getLogLevel(log.message) === 'error').length}
          </div>
        </div>
        <div className="bg-gray-900 p-3 rounded-lg">
          <div className="text-sm text-gray-400">Latest</div>
          <div className="text-white truncate">
            {logs.length > 0 ? new Date(logs[logs.length - 1].timestamp).toLocaleTimeString() : '--:--:--'}
          </div>
        </div>
      </div>
    </div>
  );
}