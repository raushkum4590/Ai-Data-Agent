"use client";

import dynamic from 'next/dynamic';
import { useState } from 'react';
import { BarChart3, Maximize2, Minimize2 } from 'lucide-react';

// Dynamically import Plotly to avoid SSR issues
const Plot = dynamic(() => import('react-plotly.js'), { ssr: false });

export default function ChartVisualization({ chart }) {
  const [isExpanded, setIsExpanded] = useState(false);

  if (!chart || !chart.data) {
    return (
      <div className="text-center text-gray-500 dark:text-gray-400 py-4">
        No chart data available
      </div>
    );
  }

  let plotlyData;
  try {
    plotlyData = JSON.parse(chart.data);
  } catch (error) {
    console.error('Error parsing chart data:', error);
    return (
      <div className="text-center text-red-500 py-4">
        Error loading chart visualization
      </div>
    );
  }

  const layout = {
    ...plotlyData.layout,
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    font: {
      color: '#374151', // gray-700
    },
    margin: { t: 40, r: 40, b: 40, l: 40 },
    height: isExpanded ? 500 : 300,
  };

  const config = {
    displayModeBar: true,
    displaylogo: false,
    modeBarButtonsToRemove: ['pan2d', 'lasso2d'],
    responsive: true,
  };

  return (
    <div className={`bg-white/80 dark:bg-gray-800/80 backdrop-blur-xl rounded-2xl shadow-xl border border-white/20 dark:border-gray-700/50 overflow-hidden transition-all duration-300 ${
      isExpanded ? 'fixed inset-4 z-50 shadow-2xl' : ''
    }`}>
      {/* Header */}
      <div className="flex justify-between items-center p-6 bg-gradient-to-r from-purple-50 to-blue-50 dark:from-purple-900/20 dark:to-blue-900/20 border-b border-gray-200/50 dark:border-gray-700/50">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-r from-purple-500 to-blue-600 rounded-xl flex items-center justify-center">
            <BarChart3 className="w-5 h-5 text-white" />
          </div>
          <div>
            <span className="font-semibold text-gray-900 dark:text-white text-lg">
              {chart.title || 'Data Visualization'}
            </span>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              Interactive chart analysis
            </p>
          </div>
        </div>
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="p-3 hover:bg-white/50 dark:hover:bg-gray-700/50 rounded-xl transition-all duration-200 shadow-sm hover:shadow-md"
        >
          {isExpanded ? (
            <Minimize2 className="w-5 h-5 text-gray-600 dark:text-gray-400" />
          ) : (
            <Maximize2 className="w-5 h-5 text-gray-600 dark:text-gray-400" />
          )}
        </button>
      </div>

      {/* Chart */}
      <div className="p-6 bg-gradient-to-b from-white/50 to-gray-50/50 dark:from-gray-800/50 dark:to-gray-900/50">
        <div className="w-full bg-white/80 dark:bg-gray-800/80 rounded-xl shadow-inner border border-gray-200/50 dark:border-gray-600/50 p-4">
          <Plot
            data={plotlyData.data}
            layout={layout}
            config={config}
            style={{ width: '100%', height: '100%' }}
          />
        </div>
      </div>

      {/* Chart Type Info */}
      <div className="px-6 pb-6">
        <div className="bg-gradient-to-r from-purple-100 to-blue-100 dark:from-purple-900/30 dark:to-blue-900/30 rounded-xl p-3 flex items-center gap-2">
          <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
          <span className="text-sm font-medium text-purple-700 dark:text-purple-300">
            Chart Type: {chart.type?.toUpperCase() || 'INTERACTIVE VISUALIZATION'}
          </span>
        </div>
      </div>
    </div>
  );
}