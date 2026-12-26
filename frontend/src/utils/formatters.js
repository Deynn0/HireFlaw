export const formatScore = (score) => `${Math.round(score * 100)}%`;

export const formatDate = (iso) => {
  if (!iso) return 'Present';
  return new Date(iso).toLocaleDateString('en-US', { year: 'numeric', month: 'short' });
};

export const formatFileSize = (bytes) => {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
};

/**
 * Classifies an error into a standardized machine-readable code, HTTP status, and human message.
 * Supports NOT_FOUND (404), UNAUTHORIZED (401/403), TIMEOUT, NETWORK, VALIDATION (422), SERVER_ERROR (>=500).
 */
export const classifyError = (err) => {
  if (!err) {
    return { code: 'UNKNOWN', status: null, message: 'An unknown error occurred.' };
  }

  // Client-side validation failure
  if (err.isValidationError || err.code === 'INVALID_JOB_ID') {
    return {
      code: 'VALIDATION',
      status: 400,
      message: err.message || 'Invalid request parameters.',
    };
  }

  // Abort / Cancellation
  if (err.name === 'CanceledError' || err.code === 'ERR_CANCELED') {
    return {
      code: 'CANCELED',
      status: null,
      message: 'Request was cancelled by a newer operation.',
    };
  }

  // Timeout
  if (err.code === 'ECONNABORTED' || err.message?.toLowerCase().includes('timeout')) {
    return {
      code: 'TIMEOUT',
      status: 408,
      message: 'Request timed out after 15 seconds. The server took too long to respond.',
    };
  }

  // Network offline / unreachable
  if (err.code === 'ERR_NETWORK' || !err.response) {
    const isOffline = typeof navigator !== 'undefined' && !navigator.onLine;
    return {
      code: 'NETWORK',
      status: null,
      message: isOffline
        ? 'You are currently offline. Please check your internet connection.'
        : 'Network connection failed. Unable to reach the ResumeParse server.',
    };
  }

  const status = err.response.status;
  const data = err.response.data;

  // 404 Not Found
  if (status === 404) {
    const detail = typeof data?.detail === 'string' ? data.detail : 'The requested job was not found or has expired.';
    return {
      code: 'NOT_FOUND',
      status: 404,
      message: detail,
    };
  }

  // 401 / 403 Unauthorized
  if (status === 401 || status === 403) {
    return {
      code: 'UNAUTHORIZED',
      status,
      message: 'Authentication error: You do not have permission to view this job or your session has expired.',
    };
  }

  // 422 Unprocessable Entity
  if (status === 422) {
    return {
      code: 'VALIDATION',
      status: 422,
      message: 'Malformed or invalid job identifier provided.',
    };
  }

  // 5xx Server Error
  if (status >= 500) {
    return {
      code: 'SERVER_ERROR',
      status,
      message: 'ResumeParse server encountered an internal error. Please try again shortly.',
    };
  }

  return {
    code: 'UNKNOWN',
    status,
    message: extractErrorMessage(err),
  };
};

/**
 * Extracts a clean, user-friendly error message from various error formats,
 * including Axios errors, network timeouts, and FastAPI validation error structures.
 */
export const extractErrorMessage = (err, fallback = 'Operation failed') => {
  if (!err) return fallback;
  if (typeof err === 'string') return err;

  // Validation Error
  if (err.isValidationError || err.code === 'INVALID_JOB_ID') {
    return err.message;
  }

  // Abort / Cancellation
  if (err.name === 'CanceledError' || err.code === 'ERR_CANCELED') {
    return 'Request was cancelled';
  }

  // Network Timeout
  if (err.code === 'ECONNABORTED' || err.message?.toLowerCase().includes('timeout')) {
    return 'Request timed out. The server took too long to respond.';
  }

  // General Network Failure / Offline
  if (err.code === 'ERR_NETWORK' || !err.response) {
    if (typeof navigator !== 'undefined' && !navigator.onLine) {
      return 'Network connection lost. Please check your internet connection.';
    }
    if (err.message === 'Network Error') {
      return 'Unable to reach the backend server. It may be starting up or misconfigured—please try again in a moment.';
    }
    return err.message || fallback;
  }

  // Response Payload Handling
  const status = err.response?.status;
  const data = err.response?.data;

  if (status === 404) {
    return data?.detail || 'The requested resource or job was not found.';
  }
  if (status === 401 || status === 403) {
    return 'Unauthorized: You do not have permission to view this job or your session has expired.';
  }
  if (status === 422) {
    return 'Malformed or invalid job identifier format.';
  }
  if (status >= 500) {
    return 'Internal server error encountered. Please try again.';
  }

  if (!data) return err.message || fallback;
  if (typeof data === 'string') return data;
  if (typeof data.detail === 'string') return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail.map((d) => d.msg || (typeof d === 'string' ? d : JSON.stringify(d))).join('; ');
  }
  if (typeof data.error === 'string') return data.error;
  if (typeof data.message === 'string') return data.message;

  return err.message || fallback;
};