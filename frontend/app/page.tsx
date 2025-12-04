'use client';

import { useState } from 'react';
import Link from 'next/link';
import { ProcessInvoiceResponse } from '@/lib/types';

export default function Home() {
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState<ProcessInvoiceResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleProcessInvoice = async () => {
    setProcessing(true);
    setError(null);
    setResult(null);

    try {
      const response = await fetch('/api/process-invoices', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({}),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to process invoice');
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to process invoice');
    } finally {
      setProcessing(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-8 flex justify-between items-center">
          <h1 className="text-3xl font-bold text-gray-900">Smart Invoice POC</h1>
          <div className="flex gap-4">
            <Link
              href="/dashboard"
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
            >
              View Dashboard
            </Link>
            <Link
              href="/flagged"
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
            >
              Flagged Invoices
            </Link>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-2xl font-semibold text-gray-900 mb-4">
            Process New Invoice
          </h2>
          <p className="text-gray-600 mb-6">
            Click the button below to process a new invoice from a billable event.
            The system will generate an invoice and analyze it for fraud indicators.
          </p>

          <button
            onClick={handleProcessInvoice}
            disabled={processing}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition font-semibold"
          >
            {processing ? 'Processing...' : 'Process Invoice'}
          </button>

          {error && (
            <div className="mt-6 bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-800">{error}</p>
            </div>
          )}

          {result && (
            <div className="mt-6 space-y-4">
              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <h3 className="text-lg font-semibold text-green-900 mb-2">
                  Invoice Processed Successfully
                </h3>
                <p className="text-green-800">
                  Decision: <span className="font-semibold">{result.decision}</span>
                </p>
                <p className="text-green-800">
                  Fraud Score: <span className="font-semibold">{(result.fraud_score * 100).toFixed(1)}%</span>
                </p>
              </div>

              {result.invoice && (
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <h4 className="font-semibold text-gray-900 mb-2">Invoice Details:</h4>
                  <p className="text-sm text-gray-600">
                    <strong>Number:</strong> {result.invoice.invoice_number || result.invoice.id}
                  </p>
                  <p className="text-sm text-gray-600">
                    <strong>Customer:</strong> {result.invoice.customer || 'N/A'}
                  </p>
                  <p className="text-sm text-gray-600">
                    <strong>Total:</strong> ${result.invoice.total?.toFixed(2) || '0.00'}
                  </p>
                  <p className="text-sm text-gray-600">
                    <strong>Status:</strong> {result.invoice.status || 'draft'}
                  </p>
                </div>
              )}

              {result.fraud_reasons && result.fraud_reasons.length > 0 && (
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <h4 className="font-semibold text-yellow-900 mb-2">Fraud Indicators:</h4>
                  <ul className="list-disc list-inside space-y-1">
                    {result.fraud_reasons.map((reason, index) => (
                      <li key={index} className="text-sm text-yellow-800">
                        {reason}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {result.invoice?.id && (
                <div className="mt-4">
                  <Link
                    href={`/invoice/${result.invoice.id}`}
                    className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition inline-block"
                  >
                    View Full Invoice Details
                  </Link>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}


