/**
 * API configuration for backend service
 * In Docker, uses service name. In local dev, uses localhost.
 */
export const getBackendUrl = (): string => {
  // Check if we're in a browser (client-side)
  if (typeof window !== 'undefined') {
    // Client-side: always use localhost (browser can't reach Docker service names)
    // In production, this would be your actual backend URL
    return process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
  }
  
  // Server-side (API routes): can use Docker service name
  return process.env.BACKEND_URL || 'http://localhost:8000';
};

