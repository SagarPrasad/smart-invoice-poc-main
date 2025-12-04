export interface InvoiceData {
  id?: string;
  invoice_number?: string;
  vendor?: string;
  customer?: string;
  date?: string;
  due_date?: string;
  total?: number;
  subtotal?: number;
  tax?: number;
  items?: InvoiceItem[];
  status?: 'draft' | 'pending' | 'approved' | 'flagged' | 'escalated' | 'rejected';
  escalated?: boolean;
  escalated_at?: string;
  fraud_score?: number;
  fraud_reasons?: string[];
  created_at?: string;
}

export interface InvoiceItem {
  description: string;
  quantity?: number;
  unit_price?: number;
  total?: number;
}

export interface ProcessingStatus {
  status: 'idle' | 'processing' | 'completed' | 'error';
  message?: string;
}

export interface ProcessInvoiceResponse {
  invoice: InvoiceData;
  fraud_score: number;
  fraud_reasons: string[];
  decision: string;
  error?: string;
}

export interface TraceEvent {
  timestamp: string;
  level: string;
  event_type: string;
  correlation_id?: string;
  data: {
    [key: string]: any;
  };
}

export interface InvoiceTrace {
  invoice_id: string;
  invoice_number?: string;
  trace: TraceEvent[];
  event_count: number;
}



