import { useState } from 'react';
import { Play, RefreshCw, AlertCircle, FolderInput, FolderOutput } from 'lucide-react';
import type { ProcessStatus } from '../types';

interface ControlPanelProps {
  status: ProcessStatus | null;
  onOrganize: (dryRun: boolean) => void;
  onReprocess: (dryRun: boolean, limit?: number) => void;
  isProcessing: boolean;
}

export default function ControlPanel({
  status,
  onOrganize,
  onReprocess,
  isProcessing
}: ControlPanelProps) {
  const [dryRun, setDryRun] = useState(false);
  const [reprocessLimit, setReprocessLimit] = useState<string>('');

  const handleOrganize = () => {
    onOrganize(dryRun);
  };

  const handleReprocess = () => {
    const limit = reprocessLimit ? parseInt(reprocessLimit, 10) : undefined;
    onReprocess(dryRun, limit);
  };

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Book Organizer Control Panel</h2>
        <div className="flex items-center space-x-2">
          <div className={`px-3 py-1 rounded-full text-sm font-medium ${isProcessing ? 'bg-yellow-500 text-yellow-900' : 'bg-green-500 text-green-900'}`}>
            {isProcessing ? 'Processing...' : 'Ready'}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        <div className="bg-gray-900 p-4 rounded-lg">
          <div className="flex items-center mb-3">
            <FolderInput className="w-5 h-5 text-blue-400 mr-2" />
            <h3 className="text-lg font-semibold text-white">Source Directory</h3>
          </div>
          <p className="text-gray-300 text-sm font-mono truncate">{status?.sourceDir || '/mnt/c/Books/unprocessed'}</p>
        </div>

        <div className="bg-gray-900 p-4 rounded-lg">
          <div className="flex items-center mb-3">
            <FolderOutput className="w-5 h-5 text-green-400 mr-2" />
            <h3 className="text-lg font-semibold text-white">Target Directory</h3>
          </div>
          <p className="text-gray-300 text-sm font-mono truncate">{status?.targetDir || '/mnt/c/Books/organized'}</p>
        </div>
      </div>

      <div className="mb-6">
        <label className="flex items-center space-x-3 cursor-pointer">
          <input
            type="checkbox"
            checked={dryRun}
            onChange={(e) => setDryRun(e.target.checked)}
            className="w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
            disabled={isProcessing}
          />
          <span className="text-gray-300">Dry Run (preview changes without executing)</span>
        </label>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div className="bg-blue-900/30 border border-blue-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-3">Main Organization</h3>
          <p className="text-gray-300 text-sm mb-4">
            Process all files from the source directory. Detects duplicates and organizes by subject/author.
          </p>
          <button
            onClick={handleOrganize}
            disabled={isProcessing}
            className={`w-full flex items-center justify-center py-3 px-4 rounded-lg font-medium ${isProcessing ? 'bg-gray-700 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700'}`}
          >
            <Play className="w-5 h-5 mr-2" />
            {dryRun ? 'Preview Organization' : 'Start Organization'}
          </button>
        </div>

        <div className="bg-purple-900/30 border border-purple-700 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-3">Reprocess Unknown</h3>
          <p className="text-gray-300 text-sm mb-4">
            Reprocess files in the Unknown folder using improved classification.
          </p>

          <div className="mb-4">
            <label className="block text-sm text-gray-400 mb-2">Limit (optional)</label>
            <input
              type="number"
              value={reprocessLimit}
              onChange={(e) => setReprocessLimit(e.target.value)}
              placeholder="Number of files to process"
              className="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white"
              disabled={isProcessing}
              min="1"
            />
          </div>

          <button
            onClick={handleReprocess}
            disabled={isProcessing}
            className={`w-full flex items-center justify-center py-3 px-4 rounded-lg font-medium ${isProcessing ? 'bg-gray-700 cursor-not-allowed' : 'bg-purple-600 hover:bg-purple-700'}`}
          >
            <RefreshCw className="w-5 h-5 mr-2" />
            {dryRun ? 'Preview Reprocess' : 'Reprocess Unknown'}
          </button>
        </div>
      </div>

      {status?.lastRun && (
        <div className="bg-gray-900/50 border border-gray-700 rounded-lg p-4">
          <div className="flex items-center mb-2">
            <AlertCircle className="w-5 h-5 text-yellow-400 mr-2" />
            <h3 className="text-lg font-semibold text-white">Last Run</h3>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-400">Last Modified</p>
              <p className="text-white">
                {new Date(status.lastRun.lastModified).toLocaleString()}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-400">Log Size</p>
              <p className="text-white">
                {(status.lastRun.fileSize / 1024).toFixed(2)} KB
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}