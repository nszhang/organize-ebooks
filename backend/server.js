const express = require('express');
const cors = require('cors');
const { spawn, exec } = require('child_process');
const path = require('path');
const fs = require('fs');
const WebSocket = require('ws');

const app = express();
const PORT = 3001;

// Middleware
app.use(cors());
app.use(express.json());

// Paths
const PROJECT_ROOT = path.join(__dirname, '..');
const ORGANIZE_SCRIPT = path.join(PROJECT_ROOT, 'organize_books.py');
const REPROCESS_SCRIPT = path.join(PROJECT_ROOT, 'reprocess_unknown.py');
const CONFIG_FILE = path.join(PROJECT_ROOT, 'config.py');
const LOG_FILE = path.join(PROJECT_ROOT, 'organize_books.log');
const SERVER_CONFIG_FILE = path.join(PROJECT_ROOT, '.server-config.json');

// Store active processes and config
let activeProcess = null;
let logClients = new Set();

// Load or initialize server configuration
let serverConfig = {
  sourceDir: '/mnt/c/Books/unprocessed',
  targetDir: '/mnt/c/Books/organized'
};

// Load config from file if it exists
if (fs.existsSync(SERVER_CONFIG_FILE)) {
  try {
    const configData = fs.readFileSync(SERVER_CONFIG_FILE, 'utf8');
    serverConfig = JSON.parse(configData);
  } catch (error) {
    console.error('Failed to load server config:', error);
  }
}

// Helper to save server configuration
function saveServerConfig() {
  try {
    fs.writeFileSync(SERVER_CONFIG_FILE, JSON.stringify(serverConfig, null, 2));
  } catch (error) {
    console.error('Failed to save server config:', error);
  }
}

// WebSocket server for real-time logs
const wss = new WebSocket.Server({ port: 3002 });

wss.on('connection', (ws) => {
  logClients.add(ws);
  console.log('New log client connected');

  ws.on('close', () => {
    logClients.delete(ws);
    console.log('Log client disconnected');
  });

  ws.on('error', (error) => {
    console.error('WebSocket error:', error);
  });
});

function broadcastLog(message, level = 'info') {
  const logMessage = JSON.stringify({
    type: 'log',
    message,
    level,
    timestamp: new Date().toISOString()
  });
  logClients.forEach(client => {
    if (client.readyState === WebSocket.OPEN) {
      client.send(logMessage);
    }
  });
}

// Helper to run Python script
function runPythonScript(scriptPath, args = [], callback) {
  if (activeProcess) {
    return callback(new Error('Another process is already running'));
  }

  const scriptArgs = [scriptPath, ...args];
  console.log(`Running: python3 ${scriptArgs.join(' ')}`);

  activeProcess = spawn('python3', scriptArgs, {
    cwd: PROJECT_ROOT,
    stdio: ['pipe', 'pipe', 'pipe']
  });

  let output = '';
  let errorOutput = '';

  // Helper to detect log level from Python output
  function detectLogLevel(message) {
    const lowerMessage = message.toLowerCase();
    // Python logging format: "2026-01-18 00:13:31 - LEVEL - message"
    const levelMatch = message.match(/\s-\s(ERROR|WARNING|WARN|INFO|DEBUG)\s-/i);
    if (levelMatch) {
      const level = levelMatch[1].toUpperCase();
      if (level === 'ERROR') return 'error';
      if (level === 'WARNING' || level === 'WARN') return 'warning';
      return 'info';
    }
    // Default to info if we can't determine the level
    return 'info';
  }

  activeProcess.stdout.on('data', (data) => {
    const message = data.toString().trim();
    if (!message) return;
    output += message;
    const level = detectLogLevel(message);
    broadcastLog(message, level);
    console.log(`[STDOUT] ${message}`);
  });

  activeProcess.stderr.on('data', (data) => {
    const message = data.toString().trim();
    if (!message) return;
    errorOutput += message;
    const level = detectLogLevel(message);
    broadcastLog(message, level);
    console.error(`[STDERR] ${message}`);
  });

  activeProcess.on('close', (code) => {
    console.log(`Process exited with code ${code}`);
    broadcastLog(`Process completed with exit code ${code}`);

    const result = {
      exitCode: code,
      output,
      errorOutput,
      success: code === 0
    };

    activeProcess = null;
    callback(null, result);
  });

  activeProcess.on('error', (error) => {
    console.error('Failed to start process:', error);
    broadcastLog(`[ERROR] Failed to start process: ${error.message}`);
    activeProcess = null;
    callback(error);
  });

  return activeProcess;
}

// API Routes
app.get('/api/status', (req, res) => {
  res.json({
    isRunning: activeProcess !== null,
    sourceDir: serverConfig.sourceDir,
    targetDir: serverConfig.targetDir,
    lastRun: getLastRunStats()
  });
});

// Get current directory configuration
app.get('/api/directories', (req, res) => {
  res.json({
    sourceDir: serverConfig.sourceDir,
    targetDir: serverConfig.targetDir
  });
});

// Update directory configuration
app.post('/api/directories', (req, res) => {
  const { sourceDir, targetDir } = req.body;

  // Validate paths
  if (sourceDir) {
    if (!fs.existsSync(sourceDir)) {
      return res.status(400).json({ error: 'Source directory does not exist' });
    }
    serverConfig.sourceDir = sourceDir;
  }

  if (targetDir) {
    // Create target directory if it doesn't exist
    if (!fs.existsSync(targetDir)) {
      try {
        fs.mkdirSync(targetDir, { recursive: true });
      } catch (error) {
        return res.status(400).json({ error: 'Failed to create target directory' });
      }
    }
    serverConfig.targetDir = targetDir;
  }

  saveServerConfig();

  res.json({
    sourceDir: serverConfig.sourceDir,
    targetDir: serverConfig.targetDir
  });
});

app.post('/api/organize', (req, res) => {
  const { dryRun = false } = req.body;

  const args = [];
  if (dryRun) {
    args.push('--dry-run');
  }

  runPythonScript(ORGANIZE_SCRIPT, args, (error, result) => {
    if (error) {
      console.error('Organize error:', error);
      if (!res.headersSent) {
        return res.status(400).json({ error: error.message || 'Failed to start organization' });
      }
      return;
    }
    if (!res.headersSent) {
      res.json(result);
    }
  });
});

app.post('/api/reprocess-unknown', (req, res) => {
  const { dryRun = false, limit } = req.body;

  const args = [];
  if (dryRun) {
    args.push('--dry-run');
  }
  if (limit) {
    args.push('--limit', limit.toString());
  }

  runPythonScript(REPROCESS_SCRIPT, args, (error, result) => {
    if (error) {
      console.error('Reprocess error:', error);
      if (!res.headersSent) {
        return res.status(400).json({ error: error.message || 'Failed to start reprocess' });
      }
      return;
    }
    if (!res.headersSent) {
      res.json(result);
    }
  });
});

app.get('/api/stats', (req, res) => {
  try {
    const stats = getOrganizationStats();
    res.json(stats);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/directory-structure', (req, res) => {
  try {
    const structure = getDirectoryStructure(serverConfig.targetDir);
    res.json(structure);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

app.get('/api/logs', (req, res) => {
  try {
    const logs = getRecentLogs();
    res.json({ logs });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Helper functions
function getLastRunStats() {
  try {
    if (!fs.existsSync(LOG_FILE)) {
      return null;
    }

    const stats = fs.statSync(LOG_FILE);
    return {
      lastModified: stats.mtime,
      fileSize: stats.size
    };
  } catch (error) {
    console.error('Error getting last run stats:', error);
    return null;
  }
}

function getOrganizationStats() {
  const stats = {
    sourceDir: serverConfig.sourceDir,
    targetDir: serverConfig.targetDir,
    subjects: {},
    totalFiles: 0,
    unknownFiles: 0
  };

  try {
    if (fs.existsSync(serverConfig.targetDir)) {
      const subjects = fs.readdirSync(serverConfig.targetDir);

      subjects.forEach(subject => {
        const subjectPath = path.join(serverConfig.targetDir, subject);
        if (fs.statSync(subjectPath).isDirectory()) {
          const authors = fs.readdirSync(subjectPath);
          let subjectFileCount = 0;

          authors.forEach(author => {
            const authorPath = path.join(subjectPath, author);
            if (fs.statSync(authorPath).isDirectory()) {
              const files = fs.readdirSync(authorPath).filter(f =>
                f.endsWith('.epub') || f.endsWith('.pdf') || f.endsWith('.mobi') ||
                f.endsWith('.azw3') || f.endsWith('.djvu') || f.endsWith('.txt')
              );
              subjectFileCount += files.length;
            }
          });

          stats.subjects[subject] = {
            authors: authors.length,
            files: subjectFileCount
          };
          stats.totalFiles += subjectFileCount;

          if (subject === 'Unknown') {
            stats.unknownFiles = subjectFileCount;
          }
        }
      });
    }

    // Count files in source directory
    if (fs.existsSync(serverConfig.sourceDir)) {
      const sourceFiles = fs.readdirSync(serverConfig.sourceDir).filter(f =>
        f.endsWith('.epub') || f.endsWith('.pdf') || f.endsWith('.mobi') ||
        f.endsWith('.azw3') || f.endsWith('.djvu') || f.endsWith('.txt') || f.endsWith('.rar')
      );
      stats.sourceFiles = sourceFiles.length;
    }

  } catch (error) {
    console.error('Error calculating stats:', error);
  }

  return stats;
}

function getDirectoryStructure(dir, depth = 0) {
  if (depth > 5) return null; // Limit depth

  try {
    if (!fs.existsSync(dir)) {
      return null;
    }

    const structure = {
      name: path.basename(dir),
      path: dir,
      type: 'directory',
      children: []
    };

    const items = fs.readdirSync(dir);

    for (const item of items) {
      const itemPath = path.join(dir, item);
      const stat = fs.statSync(itemPath);

      if (stat.isDirectory()) {
        if (depth < 3) { // Limit recursion for performance
          structure.children.push(getDirectoryStructure(itemPath, depth + 1));
        } else {
          structure.children.push({
            name: item,
            path: itemPath,
            type: 'directory',
            children: []
          });
        }
      } else if (stat.isFile()) {
        // Only include book files at deeper levels
        if (depth >= 2) {
          structure.children.push({
            name: item,
            path: itemPath,
            type: 'file',
            size: stat.size,
            modified: stat.mtime
          });
        }
      }
    }

    return structure;
  } catch (error) {
    console.error('Error reading directory:', error);
    return {
      name: path.basename(dir),
      path: dir,
      type: 'directory',
      error: error.message,
      children: []
    };
  }
}

function getRecentLogs() {
  try {
    if (!fs.existsSync(LOG_FILE)) {
      return [];
    }

    const logContent = fs.readFileSync(LOG_FILE, 'utf8');
    const lines = logContent.split('\n').filter(line => line.trim());

    // Return last 100 lines
    return lines.slice(-100);
  } catch (error) {
    console.error('Error reading logs:', error);
    return [];
  }
}

// Start servers
app.listen(PORT, () => {
  console.log(`Backend server running on http://localhost:${PORT}`);
});

console.log(`WebSocket server running on ws://localhost:3002`);