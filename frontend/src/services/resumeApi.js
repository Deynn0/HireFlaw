import api from './api';
import { isValidJobId } from '../utils/validators';

/**
 * Normalizes and sanitizes raw job records returned by the API (Edge Case 7).
 * Guarantees consistent property shapes, safe defaults, and normalized statuses,
 * preventing null-reference runtime exceptions across frontend views.
 */
export const normalizeJobData = (raw) => {
  if (!raw || typeof raw !== 'object') {
    return {
      job_id: '',
      status: 'unknown',
      error: 'Invalid response payload received from server',
      parsed_data: null,
      validation: null,
    };
  }

  // Normalize status casing and aliases
  let normStatus = String(raw.status || 'queued').toLowerCase().trim();
  if (normStatus === 'running') normStatus = 'processing';
  if (normStatus === 'done') normStatus = 'completed';
  if (normStatus === 'error') normStatus = 'failed';
  if (!['queued', 'processing', 'completed', 'failed', 'retrying'].includes(normStatus)) {
    normStatus = 'queued';
  }

  // Safe parsed_data normalization
  let parsedData = null;
  if (raw.parsed_data && typeof raw.parsed_data === 'object') {
    parsedData = {
      ...raw.parsed_data,
      name: raw.parsed_data.name || raw.candidate_name || null,
      email: raw.parsed_data.email || null,
      phone: raw.parsed_data.phone || null,
      location: raw.parsed_data.location || null,
      summary: raw.parsed_data.summary || null,
      skills: Array.isArray(raw.parsed_data.skills) ? raw.parsed_data.skills : [],
      experience: Array.isArray(raw.parsed_data.experience) ? raw.parsed_data.experience : [],
      education: Array.isArray(raw.parsed_data.education) ? raw.parsed_data.education : [],
    };
  }

  return {
    job_id: String(raw.job_id || raw.id || '').trim(),
    status: normStatus,
    candidate_id: raw.candidate_id || null,
    candidate_name: raw.candidate_name || parsedData?.name || null,
    filename: raw.filename || null,
    file_type: (raw.file_type || (raw.filename ? raw.filename.split('.').pop() : 'pdf') || 'pdf').toLowerCase(),
    created_at: raw.created_at || null,
    processing_time_ms: typeof raw.processing_time_ms === 'number' ? raw.processing_time_ms : null,
    estimated_seconds: typeof raw.estimated_seconds === 'number' ? raw.estimated_seconds : null,
    error: raw.error ? String(raw.error) : null,
    parsed_data: parsedData,
    validation: raw.validation && typeof raw.validation === 'object' ? raw.validation : null,
  };
};

/**
 * In-flight promise cache to coalesce duplicate requests (Edge Case 8).
 * Key: sanitized jobId -> Value: active Promise<AxiosResponse>
 */
const inFlightJobRequests = new Map();

/**
 * Uploads a resume document for asynchronous parsing.
 * Supports cancellation signals and custom timeouts.
 */
export const uploadResume = (file, webhookUrl, priority, options = {}) => {
  const fd = new FormData();
  fd.append('file', file);
  if (webhookUrl) fd.append('webhook_url', webhookUrl);
  if (priority) fd.append('priority', priority);

  return api.post('/parse', fd, {
    signal: options.signal,
    timeout: options.timeout || 45000,
  });
};

/**
 * Retrieves the details and current processing state of a single parsing job.
 * Handles Edge Cases:
 * 1. Missing, empty, or invalid job IDs checked before request initiation.
 * 7. Safely normalizes null, empty, or unexpected response payloads.
 * 8. Deduplicates concurrent in-flight requests for the same job ID.
 * 9. Supports AbortSignal to cancel stale requests.
 *
 * @param {string|number} jobId - Target job identifier (UUID or safe ID)
 * @param {object} options - Optional Axios configuration (signal, timeout, skipDeduplication)
 * @returns {Promise<{ data: object }>} Axios-like response with normalized job data
 */
export const getJob = (jobId, options = {}) => {
  // Edge Case 1: Missing, empty, or invalid job ID validation
  const sanitizedId = typeof jobId === 'string' ? jobId.trim() : String(jobId || '').trim();

  if (!sanitizedId || !isValidJobId(sanitizedId)) {
    const error = new Error(`Cannot query job: Invalid or missing Job ID ("${jobId}")`);
    error.isValidationError = true;
    error.code = 'INVALID_JOB_ID';
    return Promise.reject(error);
  }

  // Edge Case 8: In-flight deduplication / request coalescing
  // If an identical request is already active and no caller-specific signal is attached, reuse it.
  if (!options.signal && !options.skipDeduplication && inFlightJobRequests.has(sanitizedId)) {
    return inFlightJobRequests.get(sanitizedId);
  }

  const requestPromise = (async () => {
    try {
      const res = await api.get(`/parse/${encodeURIComponent(sanitizedId)}`, {
        signal: options.signal,
        timeout: options.timeout || 15000,
      });

      // Edge Case 7: Normalize response payload safely
      return {
        ...res,
        data: normalizeJobData(res.data),
      };
    } finally {
      inFlightJobRequests.delete(sanitizedId);
    }
  })();

  if (!options.signal && !options.skipDeduplication) {
    inFlightJobRequests.set(sanitizedId, requestPromise);
  }

  return requestPromise;
};

/**
 * Backwards-compatible alias for getJob()
 */
export const getParseStatus = getJob;

/**
 * Fetches recent resume parsing jobs with normalized record structures.
 */
export const listParseJobs = async (options = {}) => {
  const res = await api.get('/parse', {
    signal: options.signal,
    timeout: options.timeout || 15000,
  });

  if (Array.isArray(res.data)) {
    res.data = res.data.map(normalizeJobData);
  }

  return res;
};

/**
 * Deletes or cancels a parsing job from history.
 * Validates the jobId first to prevent malformed requests.
 */
export const deleteParseJob = (jobId, options = {}) => {
  const sanitizedId = typeof jobId === 'string' ? jobId.trim() : String(jobId || '').trim();

  if (!sanitizedId || !isValidJobId(sanitizedId)) {
    const error = new Error(`Cannot delete parse job: Invalid or missing Job ID ("${jobId}")`);
    error.isValidationError = true;
    error.code = 'INVALID_JOB_ID';
    return Promise.reject(error);
  }

  return api.delete(`/parse/${encodeURIComponent(sanitizedId)}`, {
    signal: options.signal,
    timeout: options.timeout || 15000,
  });
};

/**
 * Batch resume uploads.
 */
export const uploadBatch = (files, options = {}) => {
  const fd = new FormData();
  files.forEach((f) => fd.append('files', f));

  return api.post('/batch', fd, {
    signal: options.signal,
    timeout: options.timeout || 60000,
  });
};