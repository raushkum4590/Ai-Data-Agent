"use client";

import { useState } from 'react';
import { CheckCircle, XCircle, RefreshCw } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8001';

export default function ConnectionTest() {
  const [connectionStatus, setConnectionStatus] = useState(null);
  const [isTestingHealth, setIsTestingHealth] = useState(false);
  const [isTestingSchema, setIsTestingSchema] = useState(false);
  const [healthResponse, setHealthResponse] = useState(null);
  const [schemaResponse, setSchemaResponse] = useState(null);

  const testHealthEndpoint = async () => {
    setIsTestingHealth(true);
    setHealthResponse(null);
    
    try {
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        setHealthResponse({ success: true, data, status: response.status });
        setConnectionStatus('connected');
      } else {
        setHealthResponse({ success: false, error: `HTTP ${response.status}`, status: response.status });
        setConnectionStatus('error');
      }
    } catch (error) {
      setHealthResponse({ success: false, error: error.message });
      setConnectionStatus('error');
    } finally {
      setIsTestingHealth(false);
    }
  };

  const testSchemaEndpoint = async () => {
    setIsTestingSchema(true);
    setSchemaResponse(null);
    
    try {
      const response = await fetch(`${API_BASE_URL}/schema`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        setSchemaResponse({ 
          success: true, 
          data: { tableCount: Object.keys(data).length, tables: Object.keys(data) }, 
          status: response.status 
        });
      } else {
        setSchemaResponse({ success: false, error: `HTTP ${response.status}`, status: response.status });
      }
    } catch (error) {
      setSchemaResponse({ success: false, error: error.message });
    } finally {
      setIsTestingSchema(false);
    }
  };

  return (
    <div className="bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-3xl shadow-2xl p-8 border border-white/20 dark:border-gray-700/50 animate-fade-in">
      {/* Header */}
      <div className="text-center mb-8">
        <div className="w-16 h-16 mx-auto mb-4 bg-gradient-to-r from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center">
          <RefreshCw className="w-8 h-8 text-white" />
        </div>
        <h3 className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-2">
          Connection Diagnostics
        </h3>
        <p className="text-gray-600 dark:text-gray-400">Test your backend API connectivity and health status</p>
      </div>
      
      <div className="space-y-6">
        {/* Action Buttons */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            onClick={testHealthEndpoint}
            disabled={isTestingHealth}
            className="bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white px-6 py-4 rounded-2xl flex items-center justify-center gap-3 disabled:opacity-50 transition-all duration-300 shadow-lg hover:shadow-xl transform hover:scale-105 disabled:transform-none"
          >
            {isTestingHealth ? (
              <RefreshCw className="w-5 h-5 animate-spin" />
            ) : (
              <CheckCircle className="w-5 h-5" />
            )}
            <span className="font-semibold">Test Health Endpoint</span>
          </button>
          
          <button
            onClick={testSchemaEndpoint}
            disabled={isTestingSchema}
            className="bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 text-white px-6 py-4 rounded-2xl flex items-center justify-center gap-3 disabled:opacity-50 transition-all duration-300 shadow-lg hover:shadow-xl transform hover:scale-105 disabled:transform-none"
          >
            {isTestingSchema ? (
              <RefreshCw className="w-5 h-5 animate-spin" />
            ) : (
              <CheckCircle className="w-5 h-5" />
            )}
            <span className="font-semibold">Test Schema Endpoint</span>
          </button>
        </div>

        {/* Connection Status */}
        {connectionStatus && (
          <div className={`p-6 rounded-2xl shadow-lg animate-slide-up ${
            connectionStatus === 'connected' 
              ? 'bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-900/30 dark:to-emerald-900/30 border border-green-200 dark:border-green-700' 
              : 'bg-gradient-to-r from-red-50 to-rose-50 dark:from-red-900/30 dark:to-rose-900/30 border border-red-200 dark:border-red-700'
          }`}>
            <div className="flex items-center gap-4">
              <div className={`w-12 h-12 rounded-2xl flex items-center justify-center ${
                connectionStatus === 'connected'
                  ? 'bg-green-500'
                  : 'bg-red-500'
              }`}>
                {connectionStatus === 'connected' ? (
                  <CheckCircle className="w-6 h-6 text-white" />
                ) : (
                  <XCircle className="w-6 h-6 text-white" />
                )}
              </div>
              <div>
                <h4 className={`text-lg font-semibold ${
                  connectionStatus === 'connected' 
                    ? 'text-green-800 dark:text-green-200' 
                    : 'text-red-800 dark:text-red-200'
                }`}>
                  {connectionStatus === 'connected' ? 'Backend Connected!' : 'Connection Error'}
                </h4>
                <p className={`text-sm ${
                  connectionStatus === 'connected' 
                    ? 'text-green-600 dark:text-green-300' 
                    : 'text-red-600 dark:text-red-300'
                }`}>
                  {connectionStatus === 'connected' 
                    ? 'All systems operational and ready to process requests' 
                    : 'Unable to establish connection with the backend server'
                  }
                </p>
              </div>
              {connectionStatus === 'connected' && (
                <div className="ml-auto">
                  <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Health Response */}
        {healthResponse && (
          <div className="bg-white/50 dark:bg-gray-800/50 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200 dark:border-gray-600 overflow-hidden animate-slide-up">
            <div className="bg-gradient-to-r from-blue-500 to-purple-600 text-white p-4">
              <h4 className="font-semibold flex items-center gap-2">
                <div className="w-6 h-6 bg-white/20 rounded-lg flex items-center justify-center">
                  <CheckCircle className="w-3 h-3" />
                </div>
                Health Endpoint Response
              </h4>
            </div>
            <div className="p-6">
              <div className="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-4 font-mono text-sm">
                <pre className="overflow-x-auto text-gray-800 dark:text-gray-200">
                  {JSON.stringify(healthResponse, null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}

        {/* Schema Response */}
        {schemaResponse && (
          <div className="bg-white/50 dark:bg-gray-800/50 backdrop-blur-sm rounded-2xl shadow-lg border border-gray-200 dark:border-gray-600 overflow-hidden animate-slide-up">
            <div className="bg-gradient-to-r from-green-500 to-emerald-600 text-white p-4">
              <h4 className="font-semibold flex items-center gap-2">
                <div className="w-6 h-6 bg-white/20 rounded-lg flex items-center justify-center">
                  <CheckCircle className="w-3 h-3" />
                </div>
                Schema Endpoint Response
              </h4>
            </div>
            <div className="p-6">
              <div className="bg-gray-50 dark:bg-gray-700/50 rounded-xl p-4 font-mono text-sm">
                <pre className="overflow-x-auto text-gray-800 dark:text-gray-200">
                  {JSON.stringify(schemaResponse, null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}

        {/* Information Panel */}
        <div className="bg-gradient-to-r from-gray-50 to-blue-50 dark:from-gray-800 dark:to-gray-700 rounded-2xl p-6 border border-gray-200 dark:border-gray-600">
          <h4 className="font-semibold text-gray-800 dark:text-gray-200 mb-4 flex items-center gap-2">
            <div className="w-5 h-5 bg-blue-500 rounded-lg flex items-center justify-center">
              <span className="text-white text-xs">ℹ</span>
            </div>
            Connection Information
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div className="bg-white/80 dark:bg-gray-800/80 rounded-xl p-4">
              <span className="font-medium text-gray-700 dark:text-gray-300">Backend URL:</span>
              <p className="text-blue-600 dark:text-blue-400 font-mono mt-1">{API_BASE_URL}</p>
            </div>
            <div className="bg-white/80 dark:bg-gray-800/80 rounded-xl p-4">
              <span className="font-medium text-gray-700 dark:text-gray-300">Frontend URL:</span>
              <p className="text-blue-600 dark:text-blue-400 font-mono mt-1">http://localhost:3000</p>
            </div>
          </div>
          <div className="mt-4 p-4 bg-amber-50 dark:bg-amber-900/20 rounded-xl border border-amber-200 dark:border-amber-700">
            <p className="text-amber-800 dark:text-amber-200 text-sm">
              💡 <strong>Troubleshooting:</strong> If tests fail, ensure the Python backend is running and accessible at the specified URL.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}