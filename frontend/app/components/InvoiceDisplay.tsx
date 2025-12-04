'use client';

import { useState } from 'react';
import { InvoiceData } from '@/lib/types';

interface InvoiceDisplayProps {
  invoiceData: InvoiceData;
  onQuery: (query: string) => void;
}

export function InvoiceDisplay({ invoiceData, onQuery }: InvoiceDisplayProps) {
  const [query, setQuery] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      onQuery(query);
      setQuery('');
    }
  };

  return (
    <div className="space-y-4">
      <div className="border rounded-lg p-4 bg-gray-50">
        <h2 className="text-xl font-semibold mb-4">Extracted Invoice Data</h2>
        <div className="grid grid-cols-2 gap-4">
          {invoiceData.vendor && (
            <div>
              <span className="font-medium text-gray-700">Vendor:</span>
              <p className="text-gray-900">{invoiceData.vendor}</p>
            </div>
          )}
          {invoiceData.invoiceNumber && (
            <div>
              <span className="font-medium text-gray-700">Invoice #:</span>
              <p className="text-gray-900">{invoiceData.invoiceNumber}</p>
            </div>
          )}
          {invoiceData.date && (
            <div>
              <span className="font-medium text-gray-700">Date:</span>
              <p className="text-gray-900">{invoiceData.date}</p>
            </div>
          )}
          {invoiceData.dueDate && (
            <div>
              <span className="font-medium text-gray-700">Due Date:</span>
              <p className="text-gray-900">{invoiceData.dueDate}</p>
            </div>
          )}
          {invoiceData.total !== undefined && (
            <div>
              <span className="font-medium text-gray-700">Total:</span>
              <p className="text-gray-900">${invoiceData.total.toFixed(2)}</p>
            </div>
          )}
          {invoiceData.status && (
            <div>
              <span className="font-medium text-gray-700">Status:</span>
              <p className="text-gray-900">{invoiceData.status}</p>
            </div>
          )}
        </div>

        {invoiceData.items && invoiceData.items.length > 0 && (
          <div className="mt-4">
            <h3 className="font-medium text-gray-700 mb-2">Items:</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Quantity</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Unit Price</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">Total</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {invoiceData.items.map((item, idx) => (
                    <tr key={idx}>
                      <td className="px-4 py-2 text-sm text-gray-900">{item.description}</td>
                      <td className="px-4 py-2 text-sm text-gray-900">{item.quantity || '-'}</td>
                      <td className="px-4 py-2 text-sm text-gray-900">
                        {item.unitPrice ? `$${item.unitPrice.toFixed(2)}` : '-'}
                      </td>
                      <td className="px-4 py-2 text-sm text-gray-900">
                        {item.total ? `$${item.total.toFixed(2)}` : '-'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      <div className="border rounded-lg p-4">
        <h3 className="text-lg font-semibold mb-3">Ask Questions About This Invoice</h3>
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., What is the total amount? When is it due?"
            className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <button
            type="submit"
            className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            Ask
          </button>
        </form>
      </div>
    </div>
  );
}



