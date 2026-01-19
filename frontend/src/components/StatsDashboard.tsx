import { BarChart3, Folder, FileText, Users, AlertCircle, CheckCircle } from 'lucide-react';
import type { OrganizationStats } from '../types';

interface StatsDashboardProps {
  stats: OrganizationStats | null;
}

export default function StatsDashboard({ stats }: StatsDashboardProps) {
  if (!stats) {
    return (
      <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
        <div className="flex items-center mb-6">
          <BarChart3 className="w-6 h-6 text-blue-400 mr-3" />
          <h2 className="text-2xl font-bold text-white">Statistics Dashboard</h2>
        </div>
        <div className="text-gray-400 text-center py-8">
          No statistics available. Run organization to see stats.
        </div>
      </div>
    );
  }

  const subjectEntries = Object.entries(stats.subjects).sort(([, a], [, b]) => b.files - a.files);
  const topSubjects = subjectEntries.slice(0, 5);
  const otherSubjectsFiles = subjectEntries.slice(5).reduce((sum, [, data]) => sum + data.files, 0);

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          <BarChart3 className="w-6 h-6 text-blue-400 mr-3" />
          <h2 className="text-2xl font-bold text-white">Statistics Dashboard</h2>
        </div>
        <div className="text-sm text-gray-400">
          Updated: {new Date().toLocaleTimeString()}
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-gray-900 p-4 rounded-lg">
          <div className="flex items-center mb-2">
            <Folder className="w-5 h-5 text-blue-400 mr-2" />
            <div className="text-sm text-gray-400">Source Files</div>
          </div>
          <div className="text-3xl font-bold text-white">{stats.sourceFiles || 0}</div>
        </div>

        <div className="bg-gray-900 p-4 rounded-lg">
          <div className="flex items-center mb-2">
            <FileText className="w-5 h-5 text-green-400 mr-2" />
            <div className="text-sm text-gray-400">Organized Files</div>
          </div>
          <div className="text-3xl font-bold text-white">{stats.totalFiles}</div>
        </div>

        <div className="bg-gray-900 p-4 rounded-lg">
          <div className="flex items-center mb-2">
            <Users className="w-5 h-5 text-purple-400 mr-2" />
            <div className="text-sm text-gray-400">Total Authors</div>
          </div>
          <div className="text-3xl font-bold text-white">
            {Object.values(stats.subjects).reduce((sum, data) => sum + data.authors, 0)}
          </div>
        </div>

        <div className="bg-gray-900 p-4 rounded-lg">
          <div className="flex items-center mb-2">
            <AlertCircle className="w-5 h-5 text-yellow-400 mr-2" />
            <div className="text-sm text-gray-400">Unknown Files</div>
          </div>
          <div className="text-3xl font-bold text-white">{stats.unknownFiles}</div>
        </div>
      </div>

      <div className="mb-8">
        <h3 className="text-lg font-semibold text-white mb-4">Files by Subject</h3>
        <div className="space-y-3">
          {topSubjects.map(([subject, data]) => (
            <div key={subject} className="flex items-center">
              <div className="w-32 text-sm text-gray-300 capitalize">{subject}</div>
              <div className="flex-1">
                <div className="h-6 bg-gray-700 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-blue-600 rounded-full"
                    style={{ width: `${(data.files / stats.totalFiles) * 100}%` }}
                  />
                </div>
              </div>
              <div className="w-20 text-right">
                <span className="text-white font-semibold">{data.files}</span>
                <span className="text-gray-400 text-sm ml-2">
                  ({((data.files / stats.totalFiles) * 100).toFixed(1)}%)
                </span>
              </div>
            </div>
          ))}

          {otherSubjectsFiles > 0 && (
            <div className="flex items-center">
              <div className="w-32 text-sm text-gray-300">Other Subjects</div>
              <div className="flex-1">
                <div className="h-6 bg-gray-700 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gray-600 rounded-full"
                    style={{ width: `${(otherSubjectsFiles / stats.totalFiles) * 100}%` }}
                  />
                </div>
              </div>
              <div className="w-20 text-right">
                <span className="text-white font-semibold">{otherSubjectsFiles}</span>
                <span className="text-gray-400 text-sm ml-2">
                  ({((otherSubjectsFiles / stats.totalFiles) * 100).toFixed(1)}%)
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <h3 className="text-lg font-semibold text-white mb-4">Subject Breakdown</h3>
          <div className="bg-gray-900 rounded-lg p-4">
            {subjectEntries.map(([subject, data]) => (
              <div key={subject} className="flex justify-between items-center py-2 border-b border-gray-800 last:border-b-0">
                <div className="flex items-center">
                  <div className="w-3 h-3 rounded-full bg-blue-500 mr-3"></div>
                  <span className="text-gray-300 capitalize">{subject}</span>
                </div>
                <div className="text-right">
                  <div className="text-white font-semibold">{data.files} files</div>
                  <div className="text-gray-400 text-sm">{data.authors} authors</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h3 className="text-lg font-semibold text-white mb-4">Organization Status</h3>
          <div className="bg-gray-900 rounded-lg p-4">
            <div className="flex items-center justify-between py-3">
              <div className="flex items-center">
                <CheckCircle className="w-5 h-5 text-green-400 mr-3" />
                <span className="text-gray-300">Successfully Organized</span>
              </div>
              <div className="text-white font-semibold">
                {stats.totalFiles - stats.unknownFiles} files
              </div>
            </div>
            <div className="flex items-center justify-between py-3">
              <div className="flex items-center">
                <AlertCircle className="w-5 h-5 text-yellow-400 mr-3" />
                <span className="text-gray-300">Needs Classification</span>
              </div>
              <div className="text-white font-semibold">
                {stats.unknownFiles} files
              </div>
            </div>
            <div className="flex items-center justify-between py-3">
              <div className="flex items-center">
                <FileText className="w-5 h-5 text-blue-400 mr-3" />
                <span className="text-gray-300">Total Processed</span>
              </div>
              <div className="text-white font-semibold">
                {stats.totalFiles} files
              </div>
            </div>
            <div className="mt-4 pt-4 border-t border-gray-800">
              <div className="text-sm text-gray-400">Efficiency</div>
              <div className="text-2xl font-bold text-white">
                {stats.totalFiles > 0 ? (((stats.totalFiles - stats.unknownFiles) / stats.totalFiles) * 100).toFixed(1) : 0}%
              </div>
              <div className="text-sm text-gray-400">of files properly classified</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}