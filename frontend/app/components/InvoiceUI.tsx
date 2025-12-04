'use client';

import { useState, useRef } from 'react';
import { InvoiceData, ProcessingStatus } from '@/lib/types';
import { InvoiceUpload } from './InvoiceUpload';
import { InvoiceDisplay } from './InvoiceDisplay';
import { StatusIndicator } from './StatusIndicator';

export function InvoiceUI() {
  const [invoiceData, setInvoiceData] = useState<InvoiceData | null>(null);
  const [status, setStatus] = useState<ProcessingStatus>({ status: 'idle' });
  const [error, setError] = useState<string | null>(null);

  const handleFileUpload = async (file: File) => {
    setStatus({ status: 'processing', message: 'Uploading and processing invoice...' });
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/api/invoice/process', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Failed to process invoice: ${response.statusText}`);
      }

      const data = await response.json();
      setInvoiceData(data.extracted_data || data);
      setStatus({ status: 'completed', message: 'Invoice processed successfully' });
    } catch (err: any) {
      setError(err.message || 'Failed to process invoice');
      setStatus({ status: 'error', message: err.message });
    }
  };

  const handleQuery = async (query: string) => {
    if (!invoiceData?.id) {
      setError('Please process an invoice first');
      return;
    }

    setStatus({ status: 'processing', message: 'Processing query...' });
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/invoice/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          invoice_id: invoiceData.id,
          query: query,
        }),
      });

      if (!response.ok) {
        throw new Error(`Query failed: ${response.statusText}`);
      }

      const data = await response.json();
      setStatus({ status: 'completed', message: data.answer || 'Query processed' });
    } catch (err: any) {
      setError(err.message || 'Failed to process query');
      setStatus({ status: 'error', message: err.message });
    }
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="mb-6 flex items-center justify-between">
          <h1 className="text-3xl font-bold text-gray-800">Smart Invoice POC</h1>
          <StatusIndicator status={status} />
        </div>

        {error && (
          <div className="mb-4 p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg">
            {error}
          </div>
        )}

        <InvoiceUpload onFileUpload={handleFileUpload} disabled={status.status === 'processing'} />

        {invoiceData && (
          <div className="mt-6">
            <InvoiceDisplay invoiceData={invoiceData} onQuery={handleQuery} />
          </div>
        )}
      </div>
    </div>
  );
}



