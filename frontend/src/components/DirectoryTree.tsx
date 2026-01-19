import { useState } from 'react';
import { Folder, FolderOpen, File, ChevronRight, ChevronDown, FolderTree } from 'lucide-react';
import type { DirectoryNode } from '../types';

interface DirectoryTreeProps {
  structure: DirectoryNode | null;
  isLoading: boolean;
}

export default function DirectoryTree({ structure, isLoading }: DirectoryTreeProps) {
  const [expandedNodes, setExpandedNodes] = useState<Set<string>>(new Set());

  const toggleNode = (path: string) => {
    const newExpanded = new Set(expandedNodes);
    if (newExpanded.has(path)) {
      newExpanded.delete(path);
    } else {
      newExpanded.add(path);
    }
    setExpandedNodes(newExpanded);
  };

  const renderNode = (node: DirectoryNode, depth = 0) => {
    const isExpanded = expandedNodes.has(node.path);
    const isFile = node.type === 'file';
    const hasChildren = node.children && node.children.length > 0;

    return (
      <div key={node.path}>
        <div
          className={`flex items-center py-2 px-3 hover:bg-gray-700 rounded cursor-pointer ${depth === 0 ? 'font-semibold' : ''}`}
          style={{ paddingLeft: `${depth * 20 + 12}px` }}
          onClick={() => !isFile && toggleNode(node.path)}
        >
          {!isFile && hasChildren && (
            <span className="mr-2">
              {isExpanded ? (
                <ChevronDown className="w-4 h-4 text-gray-400" />
              ) : (
                <ChevronRight className="w-4 h-4 text-gray-400" />
              )}
            </span>
          )}
          {!isFile && !hasChildren && <span className="w-6" />}

          <span className="mr-3">
            {isFile ? (
              <File className="w-4 h-4 text-gray-400" />
            ) : isExpanded ? (
              <FolderOpen className="w-4 h-4 text-yellow-400" />
            ) : (
              <Folder className="w-4 h-4 text-yellow-400" />
            )}
          </span>

          <div className="flex-1 min-w-0">
            <div className="flex items-center">
              <span className={`truncate ${isFile ? 'text-gray-300' : 'text-white'}`}>
                {node.name}
              </span>
              {node.error && (
                <span className="ml-2 text-xs bg-red-900/50 text-red-300 px-2 py-1 rounded">
                  Error
                </span>
              )}
            </div>
            {isFile && node.size && (
              <div className="text-xs text-gray-500 mt-1">
                {(node.size / 1024).toFixed(1)} KB • {node.modified ? new Date(node.modified).toLocaleDateString() : ''}
              </div>
            )}
          </div>
        </div>

        {!isFile && isExpanded && hasChildren && node.children && (
          <div>
            {node.children.map(child => renderNode(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          <FolderTree className="w-6 h-6 text-green-400 mr-3" />
          <h2 className="text-2xl font-bold text-white">Directory Structure</h2>
        </div>
        <div className="text-sm text-gray-400">
          Showing: {structure?.name || 'organize-books'}
        </div>
      </div>

      {isLoading ? (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-white mb-4"></div>
          <div className="text-gray-400">Loading directory structure...</div>
        </div>
      ) : !structure ? (
        <div className="text-gray-400 text-center py-8">
          No directory structure available. Run organization first.
        </div>
      ) : (
        <div className="bg-gray-900 rounded-lg border border-gray-700 max-h-96 overflow-y-auto">
          {renderNode(structure)}
        </div>
      )}

      <div className="mt-6 grid grid-cols-3 gap-4">
        <div className="bg-gray-900 p-3 rounded-lg">
          <div className="text-sm text-gray-400">Directories</div>
          <div className="text-2xl font-bold text-white">
            {countDirectories(structure)}
          </div>
        </div>
        <div className="bg-gray-900 p-3 rounded-lg">
          <div className="text-sm text-gray-400">Files</div>
          <div className="text-2xl font-bold text-white">
            {countFiles(structure)}
          </div>
        </div>
        <div className="bg-gray-900 p-3 rounded-lg">
          <div className="text-sm text-gray-400">Depth</div>
          <div className="text-2xl font-bold text-white">
            {getMaxDepth(structure)}
          </div>
        </div>
      </div>
    </div>
  );
}

// Helper functions
function countDirectories(node: DirectoryNode | null): number {
  if (!node || node.type === 'file') return 0;

  let count = 1; // Count this directory
  if (node.children) {
    node.children.forEach(child => {
      count += countDirectories(child);
    });
  }
  return count;
}

function countFiles(node: DirectoryNode | null): number {
  if (!node) return 0;
  if (node.type === 'file') return 1;

  let count = 0;
  if (node.children) {
    node.children.forEach(child => {
      count += countFiles(child);
    });
  }
  return count;
}

function getMaxDepth(node: DirectoryNode | null): number {
  if (!node || node.type === 'file' || !node.children || node.children.length === 0) {
    return 0;
  }

  let maxChildDepth = 0;
  node.children.forEach(child => {
    const childDepth = getMaxDepth(child);
    if (child.type === 'directory') {
      maxChildDepth = Math.max(maxChildDepth, childDepth + 1);
    }
  });

  return maxChildDepth;
}