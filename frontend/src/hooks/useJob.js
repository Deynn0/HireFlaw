import { useState, useEffect, useCallback, useRef } from 'react';
import { getJob } from '../services/resumeApi';
import { isValidJobId } from '../utils/validators';
import { classifyError } from '../utils/formatters';

const TERMINAL_STATUSES = ['completed', 'failed', 'done', 'error'];

/**
 * Custom React hook for fetching, monitoring, and managing a single parse job.
 * Handles all 11 frontend edge cases systematically.
 *
 * @param {string|number|null} jobId - Target job identifier
 * @param {object} options - Configuration options:
 *   - autoPoll: boolean (auto-poll while job is queued/processing)
 *   - pollInterval: number in ms (default: 3000)
 *   - enabled: boolean (whether to fetch automatically, default: true)
 */
export function useJob(jobId, options = {}) {
  const { autoPoll = false, pollInterval = 3000, enabled = true } = options;

  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(false);
  const [isRefetching, setIsRefetching] = useState(false);
  const [error, setError] = useState(null);
  const [errorDetails, setErrorDetails] = useState(null);

  // Stale request guards & Concurrency control
  const requestSeqRef = useRef(0);
  const lastProcessedSeqRef = useRef(0);
  const abortControllerRef = useRef(null);
  const isFetchingRef = useRef(false);
  const pollTimerRef = useRef(null);
  const activeJobIdRef = useRef(null);

  /**
   * Clears any active polling timer.
   */
  const clearPolling = useCallback(() => {
    if (pollTimerRef.current) {
      clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  }, []);

  /**
   * Aborts in-flight network requests.
   */
  const abortInFlight = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      clearPolling();
      abortInFlight();
      isFetchingRef.current = false;
    };
  }, [clearPolling, abortInFlight]);

  /**
   * Safe setter for Job state.
   * Edge Case 9: Prevents stale or out-of-order API responses from overwriting newer details.
   */
  const setJobSafe = useCallback((incomingJob, seq = null) => {
    if (!incomingJob) return;

    const incomingId = String(incomingJob.job_id || incomingJob.id || '');

    // Discard if response is for an older job ID
    if (activeJobIdRef.current && incomingId && activeJobIdRef.current !== incomingId) {
      return;
    }

    // Discard out-of-order sequence responses
    if (seq !== null && seq < lastProcessedSeqRef.current) {
      return;
    }
    if (seq !== null) {
      lastProcessedSeqRef.current = seq;
    }

    setJob((prev) => {
      // Terminal state protection: never downgrade completed or failed back to queued/processing
      if (prev && TERMINAL_STATUSES.includes((prev.status || '').toLowerCase())) {
        const incomingStatus = (incomingJob.status || '').toLowerCase();
        if (!TERMINAL_STATUSES.includes(incomingStatus)) {
          return prev;
        }
      }
      return incomingJob;
    });
  }, []);

  /**
   * Fetches job details with all edge cases handled.
   */
  const fetchJob = useCallback(
    async (isManualRefetch = false) => {
      const sanitizedId = typeof jobId === 'string' ? jobId.trim() : String(jobId || '').trim();

      // Edge Case 1: Missing, empty, or invalid job ID
      if (!sanitizedId || !isValidJobId(sanitizedId)) {
        if (!jobId) {
          // Empty/null ID provided and no fetch should occur
          setJob(null);
          setLoading(false);
          setIsRefetching(false);
          setError(null);
          setErrorDetails(null);
          return;
        }

        clearPolling();
        setJob(null);
        setLoading(false);
        setIsRefetching(false);
        const errObj = {
          code: 'VALIDATION',
          status: 400,
          message: `Cannot retrieve job: Invalid or malformed Job ID ("${jobId}")`,
        };
        setError(errObj.message);
        setErrorDetails(errObj);
        return;
      }

      // Edge Case 8: Prevent duplicate concurrent requests
      if (isFetchingRef.current && !isManualRefetch) {
        return;
      }

      // If job ID changed, abort previous in-flight requests and clear older data
      if (activeJobIdRef.current !== sanitizedId) {
        abortInFlight();
        setJob(null);
      }

      activeJobIdRef.current = sanitizedId;
      isFetchingRef.current = true;

      if (isManualRefetch || job) {
        setIsRefetching(true);
      } else {
        setLoading(true);
      }

      setError(null);
      setErrorDetails(null);

      const controller = new AbortController();
      abortControllerRef.current = controller;
      const seq = ++requestSeqRef.current;

      try {
        const res = await getJob(sanitizedId, { signal: controller.signal });

        // Edge Case 9: Stale response protection
        if (seq < requestSeqRef.current || activeJobIdRef.current !== sanitizedId) {
          return;
        }

        const freshJob = res.data;
        setJobSafe(freshJob, seq);

        // Stop polling if job reached a terminal state
        if (TERMINAL_STATUSES.includes(freshJob.status)) {
          clearPolling();
        }
      } catch (err) {
        // Discard intentionally aborted requests
        if (err.name === 'CanceledError' || err.code === 'ERR_CANCELED') {
          return;
        }

        if (seq < requestSeqRef.current) {
          return;
        }

        const classified = classifyError(err);
        setErrorDetails(classified);
        setError(classified.message);

        // Edge Case 10: Unauthorized handling — clear any sensitive data
        if (classified.code === 'UNAUTHORIZED') {
          clearPolling();
          setJob(null);
        }

        // Edge Case 2: 404 Not Found handling
        if (classified.code === 'NOT_FOUND') {
          clearPolling();
          setJob(null);
        }
      } finally {
        isFetchingRef.current = false;
        if (seq >= requestSeqRef.current) {
          setLoading(false);
          setIsRefetching(false);
        }
      }
    },
    [jobId, job, clearPolling, abortInFlight, setJobSafe]
  );

  // Initial trigger and ID change synchronization
  useEffect(() => {
    if (!enabled) return;

    clearPolling();
    fetchJob(false);

    return () => {
      clearPolling();
      abortInFlight();
    };
  }, [jobId, enabled, fetchJob, clearPolling, abortInFlight]);

  // Edge Case 5 & Polling: Auto-poll if requested and job is non-terminal
  useEffect(() => {
    if (!autoPoll || !job || TERMINAL_STATUSES.includes(job.status)) {
      clearPolling();
      return;
    }

    pollTimerRef.current = setInterval(() => {
      fetchJob(true);
    }, pollInterval);

    return () => clearPolling();
  }, [autoPoll, job?.status, pollInterval, fetchJob, clearPolling]);

  // Derived state properties
  const status = (job?.status || 'queued').toLowerCase();
  const isQueued = status === 'queued';
  const isProcessing = status === 'processing' || status === 'running';
  const isCompleted = status === 'completed' || status === 'done';
  const isFailed = status === 'failed' || status === 'error';
  const isTerminal = isCompleted || isFailed;

  // Edge Case 6: Showing parsed resume data ONLY when processing is completed and data is available
  const hasParsedData = Boolean(job?.parsed_data && Object.keys(job.parsed_data).length > 0);
  const canDisplayParsedData = isCompleted && hasParsedData;
  const isDataPending = isQueued || isProcessing;
  const isDataUnavailable = isFailed || (isCompleted && !hasParsedData);

  // Edge Cases 2 & 10 flags
  const isNotFound = errorDetails?.code === 'NOT_FOUND';
  const isUnauthorized = errorDetails?.code === 'UNAUTHORIZED';
  const isTimeout = errorDetails?.code === 'TIMEOUT';
  const isNetworkError = errorDetails?.code === 'NETWORK';

  return {
    job,
    loading,
    isRefetching,
    error,
    errorDetails,
    status,
    isQueued,
    isProcessing,
    isCompleted,
    isFailed,
    isTerminal,
    canDisplayParsedData,
    hasParsedData,
    isDataPending,
    isDataUnavailable,
    isNotFound,
    isUnauthorized,
    isTimeout,
    isNetworkError,
    refetch: () => fetchJob(true),
    retry: () => fetchJob(true),
  };
}
