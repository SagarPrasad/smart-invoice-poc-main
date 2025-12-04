'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { InvoiceData, InvoiceTrace, TraceEvent } from '@/lib/types';

const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

export default function InvoiceDetailPage() {
  const params = useParams();
  const router = useRouter();
  const invoiceId = params.id as string;
  
  const [invoice, setInvoice] = useState<InvoiceData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [escalating, setEscalating] = useState(false);
  const [approving, setApproving] = useState(false);
  const [denying, setDenying] = useState(false);
  const [trace, setTrace] = useState<InvoiceTrace | null>(null);
  const [loadingTrace, setLoadingTrace] = useState(false);
  const [showTrace, setShowTrace] = useState(false);

  useEffect(() => {
    if (invoiceId) {
      fetchInvoice();
    }
  }, [invoiceId]);

  useEffect(() => {
    if (invoice && showTrace) {
      fetchTrace();
    }
  }, [invoice, showTrace]);

  const fetchInvoice = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoiceId}`);
      if (!response.ok) {
        if (response.status === 404) {
          throw new Error('Invoice not found');
        }
        throw new Error('Failed to fetch invoice');
      }
      const data = await response.json();
      setInvoice(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load invoice');
    } finally {
      setLoading(false);
    }
  };

  const fetchTrace = async () => {
    if (!invoiceId) return;
    
    try {
      setLoadingTrace(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoiceId}/trace`);
      if (!response.ok) {
        throw new Error('Failed to fetch trace');
      }
      const data = await response.json();
      setTrace(data);
    } catch (err) {
      console.error('Failed to load trace:', err);
      setTrace(null);
    } finally {
      setLoadingTrace(false);
    }
  };

  const formatCurrency = (amount?: number) => {
    if (amount === undefined) return '$0.00';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount);
  };

  const getStatusColor = (status?: string) => {
    switch (status) {
      case 'approved':
        return 'bg-green-100 text-green-800';
      case 'flagged':
        return 'bg-red-100 text-red-800';
      case 'escalated':
        return 'bg-purple-100 text-purple-800';
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'draft':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getEventIcon = (eventType: string) => {
    if (eventType.includes('start')) return '▶️';
    if (eventType.includes('complete') || eventType.includes('success')) return '✅';
    if (eventType.includes('error')) return '❌';
    if (eventType.includes('llm')) return '🤖';
    if (eventType.includes('workflow')) return '🔄';
    if (eventType.includes('escalat')) return '🔔';
    return '📝';
  };

  const getEventColor = (level: string) => {
    switch (level) {
      case 'ERROR':
        return 'text-red-600 bg-red-50 border-red-200';
      case 'WARNING':
        return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      default:
        return 'text-blue-600 bg-blue-50 border-blue-200';
    }
  };

  const formatEventType = (eventType: string) => {
    return eventType
      .replace(/_/g, ' ')
      .replace(/([A-Z])/g, ' $1')
      .trim()
      .split(' ')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
      .join(' ');
  };

  const handleEscalate = async () => {
    if (!invoice?.id) return;
    
    try {
      setEscalating(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoice.id}/escalate`, {
        method: 'POST',
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to escalate invoice');
      }
      
      const data = await response.json();
      setInvoice(data.invoice);
      
      // Show success message
      alert('Invoice escalated successfully!');
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to escalate invoice');
    } finally {
      setEscalating(false);
    }
  };

  const handleApprove = async () => {
    if (!invoice?.id) return;
    
    try {
      setApproving(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoice.id}/approve`, {
        method: 'POST',
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to approve invoice');
      }

      const data = await response.json();
      setInvoice(data.invoice);
      alert('Invoice approved successfully!');
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to approve invoice');
    } finally {
      setApproving(false);
    }
  };

  const handleDeny = async () => {
    if (!invoice?.id) return;
    
    const reason = prompt('Please provide a reason for denial (optional):');
    if (reason === null) return; // User cancelled
    
    try {
      setDenying(true);
      const response = await fetch(`${BACKEND_URL}/api/invoices/${invoice.id}/deny`, {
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

      const data = await response.json();
      setInvoice(data.invoice);
      alert('Invoice denied successfully!');
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to deny invoice');
    } finally {
      setDenying(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading invoice details...</p>
          </div>
        </div>
      </div>
    );
  }

  if (error || !invoice) {
    return (
      <div className="min-h-screen bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          <div className="bg-red-50 border border-red-200 rounded-lg p-6">
            <h2 className="text-xl font-semibold text-red-900 mb-2">Error</h2>
            <p className="text-red-800 mb-4">{error || 'Invoice not found'}</p>
            <div className="flex gap-4">
              <button
                onClick={() => router.back()}
                className="px-4 py-2 bg-gray-600 text-white rounded hover:bg-gray-700"
              >
                Go Back
              </button>
              <Link
                href="/dashboard"
                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                View Dashboard
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="mb-6">
          <Link
            href="/dashboard"
            className="text-blue-600 hover:text-blue-800 mb-4 inline-block"
          >
            ← Back to Dashboard
          </Link>
        </div>

        <div className="bg-white rounded-lg shadow-lg overflow-hidden">
          {/* Header */}
          <div className="bg-gradient-to-r from-blue-600 to-blue-700 px-8 py-6 text-white">
            <div className="flex justify-between items-start">
              <div>
                <h1 className="text-3xl font-bold mb-2">
                  {invoice.invoice_number || invoice.id}
                </h1>
                <p className="text-blue-100">
                  {invoice.vendor || 'Cloud Services Inc'}
                </p>
              </div>
              <div className="text-right">
                <span
                  className={`px-3 py-1 inline-flex text-sm font-semibold rounded-full bg-white ${getStatusColor(
                    invoice.status
                  )}`}
                >
                  {invoice.status || 'draft'}
                </span>
              </div>
            </div>
          </div>

          {/* Escalated Badge */}
          {invoice.status === 'escalated' && (
            <div className="bg-purple-50 border-l-4 border-purple-500 px-8 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-purple-900 mb-1">
                    🔔 Invoice Escalated
                  </h3>
                  <p className="text-purple-800">
                    This invoice has been escalated for manual review
                    {invoice.escalated_at && (
                      <span className="ml-2">
                        on {new Date(invoice.escalated_at).toLocaleString()}
                      </span>
                    )}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Fraud Alert */}
          {invoice.fraud_score !== undefined && invoice.fraud_score >= 0.4 && (
            <div className="bg-red-50 border-l-4 border-red-500 px-8 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-red-900 mb-1">
                    ⚠️ High Fraud Risk Detected
                  </h3>
                  <p className="text-red-800">
                    Risk Score: <span className="font-bold">{(invoice.fraud_score * 100).toFixed(1)}%</span>
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Invoice Details */}
          <div className="px-8 py-6">
            <div className="grid grid-cols-2 gap-6 mb-8">
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-1">Customer</h3>
                <p className="text-lg font-semibold text-gray-900">
                  {invoice.customer || 'N/A'}
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-1">Invoice Date</h3>
                <p className="text-lg font-semibold text-gray-900">
                  {invoice.date || 'N/A'}
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-1">Due Date</h3>
                <p className="text-lg font-semibold text-gray-900">
                  {invoice.due_date || 'N/A'}
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-1">Created At</h3>
                <p className="text-lg font-semibold text-gray-900">
                  {invoice.created_at ? new Date(invoice.created_at).toLocaleString() : 'N/A'}
                </p>
              </div>
            </div>

            {/* Items Table */}
            <div className="mb-8">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Invoice Items</h3>
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                        Description
                      </th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                        Quantity
                      </th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                        Unit Price
                      </th>
                      <th className="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">
                        Total
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {invoice.items && invoice.items.length > 0 ? (
                      invoice.items.map((item, index) => (
                        <tr key={index}>
                          <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-900">
                            {item.description}
                          </td>
                          <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500 text-right">
                            {item.quantity || 1}
                          </td>
                          <td className="px-4 py-4 whitespace-nowrap text-sm text-gray-500 text-right">
                            {formatCurrency(item.unit_price)}
                          </td>
                          <td className="px-4 py-4 whitespace-nowrap text-sm font-medium text-gray-900 text-right">
                            {formatCurrency(item.total)}
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr>
                        <td colSpan={4} className="px-4 py-4 text-center text-gray-500">
                          No items found
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Totals */}
            <div className="border-t border-gray-200 pt-4">
              <div className="flex justify-end">
                <div className="w-64 space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Subtotal:</span>
                    <span className="font-medium text-gray-900">
                      {formatCurrency(invoice.subtotal)}
                    </span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Tax:</span>
                    <span className="font-medium text-gray-900">
                      {formatCurrency(invoice.tax)}
                    </span>
                  </div>
                  <div className="flex justify-between text-lg font-bold border-t border-gray-200 pt-2">
                    <span>Total:</span>
                    <span className="text-blue-600">
                      {formatCurrency(invoice.total)}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            {/* Fraud Reasons */}
            {invoice.fraud_reasons && invoice.fraud_reasons.length > 0 && (
              <div className="mt-8 bg-red-50 border border-red-200 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-red-900 mb-4">
                  Fraud Detection Reasons
                </h3>
                <ul className="list-disc list-inside space-y-2">
                  {invoice.fraud_reasons.map((reason, index) => (
                    <li key={index} className="text-sm text-red-800">
                      {reason}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Action Buttons */}
            <div className="mt-8 flex gap-4 justify-end flex-wrap">
              <button
                onClick={() => {
                  setShowTrace(!showTrace);
                  if (!showTrace && !trace) {
                    fetchTrace();
                  }
                }}
                className="px-6 py-3 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition flex items-center gap-2"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" />
                </svg>
                {showTrace ? 'Hide' : 'Show'} Audit Trail
              </button>
              {invoice.status === 'pending' && (
                <>
                  <button
                    onClick={handleDeny}
                    disabled={denying || approving}
                    className="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                  >
                    {denying ? (
                      <>
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                        Denying...
                      </>
                    ) : (
                      <>
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                        Deny
                      </>
                    )}
                  </button>
                  <button
                    onClick={handleApprove}
                    disabled={approving || denying}
                    className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                  >
                    {approving ? (
                      <>
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                        Approving...
                      </>
                    ) : (
                      <>
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                        </svg>
                        Approve
                      </>
                    )}
                  </button>
                </>
              )}
              {invoice.status !== 'escalated' && invoice.status !== 'pending' && (
                <button
                  onClick={handleEscalate}
                  disabled={escalating}
                  className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                >
                  {escalating ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      Escalating...
                    </>
                  ) : (
                    <>
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                      </svg>
                      Escalate Invoice
                    </>
                  )}
                </button>
              )}
            </div>

            {/* Audit Trail / Timeline */}
            {showTrace && (
              <div className="mt-8 bg-gray-50 border border-gray-200 rounded-lg p-6">
                <div className="flex items-center justify-between mb-6">
                  <h3 className="text-xl font-semibold text-gray-900 flex items-center gap-2">
                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
                    </svg>
                    Audit Trail & Timeline
                  </h3>
                  {trace && (
                    <span className="text-sm text-gray-500">
                      {trace.event_count} events
                    </span>
                  )}
                </div>

                {loadingTrace ? (
                  <div className="text-center py-8">
                    <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-600 mx-auto"></div>
                    <p className="mt-4 text-gray-600">Loading audit trail...</p>
                  </div>
                ) : trace && trace.trace.length > 0 ? (
                  <div className="space-y-4">
                    {trace.trace.map((event: TraceEvent, index: number) => (
                      <div
                        key={index}
                        className={`border-l-4 rounded p-4 ${getEventColor(event.level)}`}
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <span className="text-xl">{getEventIcon(event.event_type)}</span>
                              <span className="font-semibold">{formatEventType(event.event_type)}</span>
                              <span className="text-xs px-2 py-1 rounded bg-white/50">
                                {event.level}
                              </span>
                            </div>
                            <p className="text-sm text-gray-600 mb-2">
                              {new Date(event.timestamp).toLocaleString()}
                            </p>
                            {event.data && Object.keys(event.data).length > 0 && (
                              <div className="mt-2 text-sm">
                                <details className="cursor-pointer">
                                  <summary className="font-medium text-gray-700">Details</summary>
                                  <pre className="mt-2 text-xs bg-white/50 p-2 rounded overflow-x-auto">
                                    {JSON.stringify(event.data, null, 2)}
                                  </pre>
                                </details>
                              </div>
                            )}
                            {event.correlation_id && (
                              <p className="text-xs text-gray-500 mt-2">
                                Correlation ID: {event.correlation_id}
                              </p>
                            )}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-8 text-gray-500">
                    <p>No audit trail events found for this invoice.</p>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

