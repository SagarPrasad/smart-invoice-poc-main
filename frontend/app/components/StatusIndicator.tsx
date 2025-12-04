'use client';

import { ProcessingStatus } from '@/lib/types';

interface StatusIndicatorProps {
  status: ProcessingStatus;
}

export function StatusIndicator({ status }: StatusIndicatorProps) {
  const getStatusColor = () => {
    switch (status.status) {
      case 'idle':
        return 'bg-gray-500';
      case 'processing':
        return 'bg-yellow-500';
      case 'completed':
        return 'bg-green-500';
      case 'error':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getStatusLabel = () => {
    switch (status.status) {
      case 'idle':
        return 'Idle';
      case 'processing':
        return 'Processing';
      case 'completed':
        return 'Completed';
      case 'error':
        return 'Error';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className="flex items-center gap-2">
      <div className={`w-3 h-3 rounded-full ${getStatusColor()} ${status.status === 'processing' ? 'animate-pulse' : ''}`} />
      <span className="text-sm font-medium text-gray-700">{getStatusLabel()}</span>
      {status.message && (
        <span className="text-xs text-gray-500">- {status.message}</span>
      )}
    </div>
  );
}



