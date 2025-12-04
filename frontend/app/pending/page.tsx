'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { InvoiceData } from '@/lib/types';

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export default function PendingInvoicesPage() {
  const [invoices, setInvoices] = useState<InvoiceData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [processing, setProcessing] = useState<string | null>(null);

  useEffect(() => {
    fetchPendingInvoices();
  }, []);

  const fetchPendingInvoices = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/pending/list`);
      if (!response.ok) throw new Error('Failed to fetch pending invoices');
      const data = await response.json();
      setInvoices(data.invoices || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load pending invoices');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (invoiceId: string) => {
    try {
      setProcessing(invoiceId);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoiceId}/approve`, {
        method: 'POST',
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to approve invoice');
      }

      // Refresh the list
      await fetchPendingInvoices();
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to approve invoice');
    } finally {
      setProcessing(null);
    }
  };

  const handleDeny = async (invoiceId: string) => {
    const reason = prompt('Please provide a reason for denial (optional):');
    
    try {
      setProcessing(invoiceId);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoiceId}/deny`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ reason: reason || undefined }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to deny invoice');
      }

      // Refresh the list
      await fetchPendingInvoices();
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to deny invoice');
    } finally {
      setProcessing(null);
    }
  };

  const formatCurrency = (amount?: number) => {
    if (amount === undefined) return '$0.00';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  const formatDate = (dateString?: string) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString();
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-yellow-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading pending invoices...</p>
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
              onClick={fetchPendingInvoices}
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
            <h1 className="text-3xl font-bold text-gray-900">Pending Review</h1>
            <p className="mt-2 text-gray-600">
              Invoices awaiting manager approval ({invoices.length})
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
            <div className="text-yellow-600 text-6xl mb-4">✅</div>
            <h2 className="text-2xl font-semibold text-gray-900 mb-2">No Pending Invoices</h2>
            <p className="text-gray-600">All invoices have been reviewed. Great job!</p>
          </div>
        ) : (
          <div className="space-y-6">
            {invoices.map((invoice) => (
              <div
                key={invoice.id}
                className="bg-white rounded-lg shadow border-l-4 border-yellow-500 overflow-hidden"
              >
                <div className="p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-xl font-semibold text-gray-900">
                        {invoice.invoice_number || invoice.id}
                      </h3>
                      <p className="text-sm text-gray-500 mt-1">
                        Customer: {invoice.customer || 'N/A'} • Date: {formatDate(invoice.date)}
                      </p>
                      <p className="text-sm text-gray-500">
                        Due Date: {formatDate(invoice.due_date)}
                      </p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-gray-900">
                        {formatCurrency(invoice.total)}
                      </div>
                      <div className="text-sm text-yellow-600 font-semibold mt-1">
                        Risk Score: {invoice.fraud_score ? (invoice.fraud_score * 100).toFixed(1) : 0}%
                      </div>
                    </div>
                  </div>

                  {/* Invoice Items */}
                  {invoice.items && invoice.items.length > 0 && (
                    <div className="mb-4 bg-gray-50 rounded-lg p-4">
                      <h4 className="text-sm font-semibold text-gray-700 mb-2">Items:</h4>
                      <ul className="space-y-1">
                        {invoice.items.map((item, index) => (
                          <li key={index} className="text-sm text-gray-600">
                            {item.description} - Qty: {item.quantity} × {formatCurrency(item.unit_price)} = {formatCurrency(item.total)}
                          </li>
                        ))}
                      </ul>
                      <div className="mt-2 pt-2 border-t border-gray-200">
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-600">Subtotal:</span>
                          <span className="font-semibold">{formatCurrency(invoice.subtotal)}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                          <span className="text-gray-600">Tax:</span>
                          <span className="font-semibold">{formatCurrency(invoice.tax)}</span>
                        </div>
                        <div className="flex justify-between text-sm font-bold">
                          <span>Total:</span>
                          <span>{formatCurrency(invoice.total)}</span>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Fraud Reasons */}
                  {invoice.fraud_reasons && invoice.fraud_reasons.length > 0 && (
                    <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-4">
                      <h4 className="text-sm font-semibold text-yellow-900 mb-2">
                        Review Notes (Fraud Indicators):
                      </h4>
                      <ul className="list-disc list-inside space-y-1">
                        {invoice.fraud_reasons.map((reason, index) => (
                          <li key={index} className="text-sm text-yellow-800">
                            {reason}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="flex gap-4 justify-end">
                    <Link
                      href={`/invoice/${invoice.id}`}
                      className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition"
                    >
                      View Details
                    </Link>
                    <button
                      onClick={() => handleDeny(invoice.id!)}
                      disabled={processing === invoice.id}
                      className="px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition font-semibold"
                    >
                      {processing === invoice.id ? 'Processing...' : 'Deny'}
                    </button>
                    <button
                      onClick={() => handleApprove(invoice.id!)}
                      disabled={processing === invoice.id}
                      className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition font-semibold"
                    >
                      {processing === invoice.id ? 'Processing...' : 'Approve'}
                    </button>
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

