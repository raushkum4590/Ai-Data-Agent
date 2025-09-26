"use client";

import { useState, useEffect, useCallback } from 'react';
import { Database, Table, Columns, Info } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8001';

export default function DatabaseSchema() {
  const [schema, setSchema] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedTable, setSelectedTable] = useState(null);

  const fetchSchema = useCallback(async (retries = 3) => {
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout
      
      const response = await fetch(`${API_BASE_URL}/schema`, {
        signal: controller.signal,
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      clearTimeout(timeoutId);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setSchema(data);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching schema:', err);
      
      if (retries > 0 && (err.name === 'AbortError' || err.message.includes('fetch'))) {
        console.log(`Retrying... ${retries} attempts left`);
        setTimeout(() => fetchSchema(retries - 1), 2000);
      } else {
        setError('Failed to fetch database schema. Make sure the backend server is running on port 8001.');
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    fetchSchema();
  }, [fetchSchema]);

  if (loading) {
    return (
      <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-3xl shadow-2xl p-12 border border-white/20 dark:border-gray-700/50 animate-fade-in">
        <div className="flex flex-col items-center justify-center">
          <div className="relative">
            <div className="animate-spin rounded-full h-16 w-16 border-4 border-gray-200 dark:border-gray-700"></div>
            <div className="animate-spin rounded-full h-16 w-16 border-4 border-blue-500 border-t-transparent absolute top-0"></div>
          </div>
          <span className="mt-6 text-lg font-medium text-gray-700 dark:text-gray-300">Loading database schema...</span>
          <div className="flex gap-1 mt-4">
            <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></div>
            <div className="w-2 h-2 bg-purple-400 rounded-full animate-pulse" style={{animationDelay: '0.2s'}}></div>
            <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse" style={{animationDelay: '0.4s'}}></div>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-3xl shadow-2xl p-12 border border-red-200/50 dark:border-red-700/50 animate-fade-in">
        <div className="text-center">
          <div className="w-20 h-20 mx-auto mb-6 bg-gradient-to-r from-red-100 to-red-50 dark:from-red-900 dark:to-red-800 rounded-2xl flex items-center justify-center">
            <Database className="w-10 h-10 text-red-500 dark:text-red-400" />
          </div>
          <h3 className="text-xl font-semibold text-red-600 dark:text-red-400 mb-2">Connection Error</h3>
          <p className="text-gray-600 dark:text-gray-400 mb-4">{error}</p>
          <button 
            onClick={() => fetchSchema()}
            className="px-6 py-3 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-xl hover:from-red-600 hover:to-red-700 transition-all duration-200 shadow-lg hover:shadow-xl transform hover:scale-105"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-3xl shadow-2xl overflow-hidden border border-white/20 dark:border-gray-700/50 animate-fade-in">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-600 via-purple-600 to-indigo-700 text-white p-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 bg-white/20 rounded-2xl flex items-center justify-center backdrop-blur-sm">
              <Database className="w-6 h-6" />
            </div>
            <div>
              <h2 className="text-2xl font-bold">Database Schema Explorer</h2>
              <p className="text-indigo-100 text-sm">Explore your database structure and relationships</p>
            </div>
          </div>
          <div className="flex items-center gap-2 bg-white/20 rounded-full px-4 py-2">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            <span className="text-sm">{Object.keys(schema || {}).length} Tables</span>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="p-8 bg-gradient-to-b from-gray-50/50 to-white/50 dark:from-gray-900/50 dark:to-gray-800/50">
        {schema && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
            {/* Tables List */}
            <div className="lg:col-span-1">
              <div className="sticky top-8">
                <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-6 flex items-center gap-3">
                  <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
                    <Table className="w-4 h-4 text-white" />
                  </div>
                  Tables ({Object.keys(schema).length})
                </h3>
                <div className="space-y-3">
                  {Object.entries(schema).map(([tableName, tableInfo]) => (
                    <button
                      key={tableName}
                      onClick={() => setSelectedTable(tableName)}
                      className={`w-full text-left p-4 rounded-2xl border transition-all duration-300 transform hover:scale-105 ${
                        selectedTable === tableName
                          ? 'bg-gradient-to-r from-blue-50 to-purple-50 border-blue-300 text-blue-900 dark:from-blue-900 dark:to-purple-900 dark:border-blue-700 dark:text-blue-100 shadow-lg'
                          : 'bg-white/80 border-gray-200 text-gray-700 hover:bg-white dark:bg-gray-800/80 dark:border-gray-600 dark:text-gray-300 dark:hover:bg-gray-700/80 shadow-sm hover:shadow-md'
                      }`}
                    >
                      <div className="font-semibold text-base">{tableName}</div>
                      <div className="text-sm opacity-75 flex items-center gap-2 mt-1">
                        <Columns className="w-3 h-3" />
                        {tableInfo.columns.length} columns
                      </div>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Table Details */}
            <div className="lg:col-span-3">
              {selectedTable ? (
                <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-2xl shadow-xl border border-white/20 dark:border-gray-700/50 p-6">
                  <div className="flex items-center justify-between mb-6">
                    <h3 className="text-2xl font-bold text-gray-900 dark:text-white flex items-center gap-3">
                      <div className="w-10 h-10 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center">
                        <Columns className="w-5 h-5 text-white" />
                      </div>
                      {selectedTable}
                    </h3>
                    <div className="bg-gradient-to-r from-indigo-100 to-purple-100 dark:from-indigo-900 dark:to-purple-900 px-4 py-2 rounded-xl">
                      <span className="text-sm font-medium text-indigo-700 dark:text-indigo-300">
                        {schema[selectedTable].columns.length} columns
                      </span>
                    </div>
                  </div>

                  {/* Columns */}
                  <div>
                    <h4 className="text-lg font-semibold text-gray-800 dark:text-gray-200 mb-4 flex items-center gap-2">
                      <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                      Column Structure
                    </h4>
                    <div className="grid gap-3">
                      {schema[selectedTable].columns.map((column, index) => (
                        <div
                          key={index}
                          className="bg-gradient-to-r from-gray-50 to-white dark:from-gray-700 dark:to-gray-800 p-4 rounded-xl border border-gray-200 dark:border-gray-600 hover:shadow-md transition-all duration-200"
                        >
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-3">
                              <div className="w-8 h-8 bg-gradient-to-r from-blue-100 to-purple-100 dark:from-blue-900 dark:to-purple-900 rounded-lg flex items-center justify-center">
                                <span className="text-xs font-bold text-blue-600 dark:text-blue-400">
                                  {index + 1}
                                </span>
                              </div>
                              <div>
                                <div className="font-semibold text-gray-900 dark:text-white">
                                  {column.name}
                                </div>
                                <div className="text-sm text-gray-500 dark:text-gray-400">
                                  Column {index + 1}
                                </div>
                              </div>
                            </div>
                            <div className="bg-gradient-to-r from-purple-100 to-blue-100 dark:from-purple-900 dark:to-blue-900 px-3 py-1 rounded-lg">
                              <span className="text-sm font-medium text-purple-700 dark:text-purple-300">
                                {column.type}
                              </span>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Sample Data */}
                  {schema[selectedTable].sample_data && schema[selectedTable].sample_data.length > 0 && (
                    <div className="mt-8">
                      <h4 className="text-lg font-semibold text-gray-800 dark:text-gray-200 mb-4 flex items-center gap-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        Sample Data
                      </h4>
                      <div className="bg-white/50 dark:bg-gray-800/50 rounded-xl border border-gray-200 dark:border-gray-600 overflow-hidden">
                        <div className="overflow-x-auto">
                          <table className="min-w-full">
                            <thead className="bg-gradient-to-r from-gray-100 to-gray-50 dark:from-gray-700 dark:to-gray-800">
                              <tr>
                                {Object.keys(schema[selectedTable].sample_data[0]).map((key) => (
                                  <th
                                    key={key}
                                    className="px-6 py-4 text-left text-sm font-semibold text-gray-700 dark:text-gray-300"
                                  >
                                    {key}
                                  </th>
                                ))}
                              </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                              {schema[selectedTable].sample_data.slice(0, 5).map((row, index) => (
                                <tr key={index} className="hover:bg-gray-50/50 dark:hover:bg-gray-700/50 transition-colors">
                                  {Object.values(row).map((value, cellIndex) => (
                                    <td
                                      key={cellIndex}
                                      className="px-6 py-4 text-sm text-gray-900 dark:text-gray-100"
                                    >
                                      {value !== null ? (
                                        <span className="bg-blue-50 dark:bg-blue-900/30 px-2 py-1 rounded text-blue-700 dark:text-blue-300">
                                          {String(value)}
                                        </span>
                                      ) : (
                                        <span className="text-gray-400 italic">NULL</span>
                                      )}
                                    </td>
                                  ))}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-2xl shadow-xl border border-white/20 dark:border-gray-700/50 p-12 text-center">
                  <div className="w-20 h-20 mx-auto mb-6 bg-gradient-to-r from-blue-100 to-purple-100 dark:from-blue-900 dark:to-purple-900 rounded-2xl flex items-center justify-center">
                    <Info className="w-10 h-10 text-blue-500 dark:text-blue-400" />
                  </div>
                  <h3 className="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-2">No Table Selected</h3>
                  <p className="text-gray-500 dark:text-gray-400 mb-6">Choose a table from the sidebar to explore its structure and sample data</p>
                  <div className="flex items-center justify-center gap-2 text-sm text-gray-400">
                    <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse"></div>
                    Ready to explore
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}