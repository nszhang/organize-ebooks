import { useState, useEffect } from 'react';

interface DirectorySelectorProps {
  onDirectoriesChange?: (sourceDir: string, targetDir: string) => void;
}

interface DirectoryConfig {
  sourceDir: string;
  targetDir: string;
}

export default function DirectorySelector({ onDirectoriesChange }: DirectorySelectorProps) {
  const [config, setConfig] = useState<DirectoryConfig>({
    sourceDir: '',
    targetDir: ''
  });
  const [isEditing, setIsEditing] = useState(false);
  const [editConfig, setEditConfig] = useState<DirectoryConfig>({
    sourceDir: '',
    targetDir: ''
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [saveSuccess, setSaveSuccess] = useState(false);

  const API_BASE = 'http://localhost:3001/api';

  useEffect(() => {
    fetchDirectories();
  }, []);

  const fetchDirectories = async () => {
    try {
      const response = await fetch(`${API_BASE}/directories`);
      if (response.ok) {
        const data = await response.json();
        setConfig(data);
        setEditConfig(data);
      }
    } catch (error) {
      console.error('Failed to fetch directories:', error);
    }
  };

  const handleSave = async () => {
    setIsLoading(true);
    setError('');
    setSaveSuccess(false);

    try {
      const response = await fetch(`${API_BASE}/directories`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editConfig)
      });

      if (response.ok) {
        const data = await response.json();
        setConfig(data);
        setIsEditing(false);
        setSaveSuccess(true);
        onDirectoriesChange?.(data.sourceDir, data.targetDir);

        // Clear success message after 3 seconds
        setTimeout(() => setSaveSuccess(false), 3000);
      } else {
        const errorData = await response.json();
        setError(errorData.error || 'Failed to update directories');
      }
    } catch (error) {
      setError('Failed to update directories');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancel = () => {
    setEditConfig(config);
    setIsEditing(false);
    setError('');
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-4">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-gray-800">Directory Configuration</h2>
        {!isEditing ? (
          <button
            onClick={() => setIsEditing(true)}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
          >
            Edit Directories
          </button>
        ) : (
          <div className="flex gap-2">
            <button
              onClick={handleSave}
              disabled={isLoading}
              className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 transition-colors disabled:opacity-50"
            >
              {isLoading ? 'Saving...' : 'Save'}
            </button>
            <button
              onClick={handleCancel}
              className="px-4 py-2 bg-gray-500 text-white rounded hover:bg-gray-600 transition-colors"
            >
              Cancel
            </button>
          </div>
        )}
      </div>

      {error && (
        <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
          {error}
        </div>
      )}

      {saveSuccess && (
        <div className="mb-4 p-3 bg-green-100 border border-green-400 text-green-700 rounded">
          Directories updated successfully!
        </div>
      )}

      <div className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Source Directory
          </label>
          {isEditing ? (
            <input
              type="text"
              value={editConfig.sourceDir}
              onChange={(e) => setEditConfig({ ...editConfig, sourceDir: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="/path/to/source/directory"
            />
          ) : (
            <div className="p-3 bg-gray-50 border border-gray-200 rounded-md font-mono text-sm">
              {config.sourceDir}
            </div>
          )}
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Target Directory
          </label>
          {isEditing ? (
            <input
              type="text"
              value={editConfig.targetDir}
              onChange={(e) => setEditConfig({ ...editConfig, targetDir: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="/path/to/target/directory"
            />
          ) : (
            <div className="p-3 bg-gray-50 border border-gray-200 rounded-md font-mono text-sm">
              {config.targetDir}
            </div>
          )}
        </div>
      </div>

      {!isEditing && (
        <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
          <p className="text-sm text-blue-700">
            <strong>Organization Structure:</strong>
          </p>
          <ul className="list-disc list-inside text-sm text-blue-600 mt-2 space-y-1">
            <li>If publisher is found: <code className="bg-blue-100 px-1 rounded">Publisher/Subject/Author/</code></li>
            <li>If no publisher: <code className="bg-blue-100 px-1 rounded">Subject/Author/</code></li>
          </ul>
        </div>
      )}
    </div>
  );
}
