'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { InvoiceData } from '@/lib/types';

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export default function FlaggedInvoicesPage() {
  const [invoices, setInvoices] = useState<InvoiceData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchFlaggedInvoices();
  }, []);

  const fetchFlaggedInvoices = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/flagged/list`);
      if (!response.ok) throw new Error('Failed to fetch flagged invoices');
      const data = await response.json();
      setInvoices(data.invoices || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load flagged invoices');
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (amount?: number) => {
    if (amount === undefined) return '$0.00';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-red-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading flagged invoices...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-7xl mx-auto">
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <p className="text-red-800">Error: {error}</p>
            <button
              onClick={fetchFlaggedInvoices}
              className="mt-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Flagged Invoices</h1>
            <p className="mt-2 text-gray-600">
              Invoices with high fraud risk scores requiring review
            </p>
          </div>
          <div className="flex gap-4">
            <Link
              href="/dashboard"
              className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
            >
              Back to Dashboard
            </Link>
            <Link
              href="/"
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
            >
              Process New Invoice
            </Link>
          </div>
        </div>

        {invoices.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center">
            <div className="text-green-600 text-6xl mb-4">✓</div>
            <h2 className="text-2xl font-semibold text-gray-900 mb-2">No Flagged Invoices</h2>
            <p className="text-gray-600">All invoices have been reviewed and approved.</p>
          </div>
        ) : (
          <div className="space-y-6">
            {invoices.map((invoice) => (
              <div
                key={invoice.id}
                className="bg-white rounded-lg shadow border-l-4 border-red-500 overflow-hidden"
              >
                <div className="p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-xl font-semibold text-gray-900">
                        {invoice.invoice_number || invoice.id}
                      </h3>
                      <p className="text-sm text-gray-500 mt-1">
                        Customer: {invoice.customer || 'N/A'} • Date: {invoice.date || 'N/A'}
                      </p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-red-600">
                        {formatCurrency(invoice.total)}
                      </div>
                      <div className="text-sm text-red-600 font-semibold mt-1">
                        Risk Score: {invoice.fraud_score ? (invoice.fraud_score * 100).toFixed(1) : 0}%
                      </div>
                    </div>
                  </div>

                  {invoice.fraud_reasons && invoice.fraud_reasons.length > 0 && (
                    <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
                      <h4 className="text-sm font-semibold text-red-900 mb-2">
                        Fraud Indicators:
                      </h4>
                      <ul className="list-disc list-inside space-y-1">
                        {invoice.fraud_reasons.map((reason, index) => (
                          <li key={index} className="text-sm text-red-800">
                            {reason}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div className="flex justify-end">
                    <Link
                      href={`/invoice/${invoice.id}`}
                      className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition"
                    >
                      View Full Details
                    </Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

