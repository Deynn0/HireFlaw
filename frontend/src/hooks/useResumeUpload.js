import { useState, useCallback, useRef, useEffect } from 'react';
import { uploadResume, getParseStatus } from '../services/resumeApi';
import { getCandidate } from '../services/candidateApi';
import { isValidJobId } from '../utils/validators';
import { extractErrorMessage } from '../utils/formatters';

/**
 * Terminal statuses that cannot be overridden by subsequent transient poll responses.
 */
const TERMINAL_STATUSES = ['completed', 'failed', 'done', 'error'];

export function useResumeUpload() {
  const [job, setJob] = useState(null);
  const [candidate, setCandidate] = useState(null);
  const [error, setError] = useState(null);
  const [networkWarning, setNetworkWarning] = useState(null);
  const [loadingState, setLoadingState] = useState('idle'); // 'idle' | 'uploading' | 'queued' | 'processing' | 'completed' | 'failed' | 'retrying'

  // Concurrency & stale response tracking refs
  const pollTimerRef = useRef(null);
  const isUploadingRef = useRef(false);
  const activeJobIdRef = useRef(null);
  const requestSeqRef = useRef(0);
  const lastProcessedSeqRef = useRef(0);
  const consecutiveErrorsRef = useRef(0);
  const cachedFileRef = useRef(null);
  const cachedOptionsRef = useRef({});
  const abortControllerRef = useRef(null);

  /**
   * Clears active polling interval
   */
  const clearPolling = useCallback(() => {
    if (pollTimerRef.current) {
      clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  }, []);

  /**
   * Aborts in-flight network requests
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
      isUploadingRef.current = false;
    };
  }, [clearPolling, abortInFlight]);

  /**
   * Safe setter for Job state.
   * Prevents stale API responses from overwriting newer job data (Edge Case 7).
   */
  const setJobSafe = useCallback((incomingJob, seq = null) => {
    if (!incomingJob) return;

    const incomingId = String(incomingJob.job_id || incomingJob.id || '');

    // Edge Case 7A: Verify response belongs to the currently active job
    if (activeJobIdRef.current && incomingId && activeJobIdRef.current !== incomingId) {
      return;
    }

    // Edge Case 7B: Discard out-of-order poll responses
    if (seq !== null && seq < lastProcessedSeqRef.current) {
      return;
    }
    if (seq !== null) {
      lastProcessedSeqRef.current = seq;
    }

    setJob((prev) => {
      // Edge Case 7C: Never allow a terminal state to regress to transient
      if (prev && TERMINAL_STATUSES.includes((prev.status || '').toLowerCase())) {
        const incomingStatus = (incomingJob.status || '').toLowerCase();
        if (!TERMINAL_STATUSES.includes(incomingStatus)) {
          return prev;
        }
      }
      return incomingJob;
    });

    // Sync loading state with job status
    const status = (incomingJob.status || '').toLowerCase();
    if (status === 'queued') {
      setLoadingState('queued');
    } else if (status === 'processing' || status === 'running') {
      setLoadingState('processing');
    } else if (status === 'completed' || status === 'done') {
      setLoadingState('completed');
    } else if (status === 'failed' || status === 'error') {
      setLoadingState('failed');
    }
  }, []);

  /**
   * Polls job status with backoff, stale response guards, and timeout limits (Edge Cases 1, 3, 6, 7).
   */
  const pollJobStatus = useCallback((jobId) => {
    clearPolling();

    // Edge Case 1: Validate Job ID before starting polling
    const sanitizedId = typeof jobId === 'string' ? jobId.trim() : String(jobId || '').trim();
    if (!sanitizedId || !isValidJobId(sanitizedId)) {
      clearPolling();
      setLoadingState('failed');
      setError('Cannot monitor status: Received an invalid or missing Job ID from server.');
      return;
    }

    activeJobIdRef.current = sanitizedId;
    consecutiveErrorsRef.current = 0;
    setNetworkWarning(null);

    let pollCount = 0;
    const maxPolls = 60; // 90 seconds max (60 * 1.5s)

    pollTimerRef.current = setInterval(async () => {
      pollCount++;
      const currentSeq = ++requestSeqRef.current;

      try {
        const res = await getParseStatus(sanitizedId);
        const currentJob = res.data;

        // Reset error count on successful communication
        consecutiveErrorsRef.current = 0;
        setNetworkWarning(null);

        // Edge Case 7: Stale response protection
        if (activeJobIdRef.current !== sanitizedId) return;
        setJobSafe(currentJob, currentSeq);

        const currentStatus = (currentJob.status || '').toLowerCase();

        // Edge Case 6: Handle status transitions
        if (currentStatus === 'completed' || currentStatus === 'done') {
          clearPolling();
          if (currentJob.candidate_id) {
            try {
              const cRes = await getCandidate(currentJob.candidate_id);
              if (activeJobIdRef.current === sanitizedId) {
                setCandidate(cRes.data);
              }
            } catch (cErr) {
              console.warn('Candidate profile query delayed:', cErr);
            }
          }
        } else if (currentStatus === 'failed' || currentStatus === 'error') {
          clearPolling();
          const failureReason = currentJob.error || 'Parsing pipeline encountered an error during extraction.';
          setError(failureReason);
        }

        // Edge Case 3: Polling timeout threshold
        if (pollCount >= maxPolls && !TERMINAL_STATUSES.includes(currentStatus)) {
          clearPolling();
          setLoadingState('failed');
          setError('Parsing operation timed out after 90 seconds. The job may still finish in the background; check Processing Jobs.');
        }
      } catch (err) {
        // Edge Case 3: Network failures, timeouts, and server errors while polling
        if (err.name === 'CanceledError' || err.code === 'ERR_CANCELED') return;

        consecutiveErrorsRef.current++;
        const httpStatus = err.response?.status;

        // If job was deleted or not found on server
        if (httpStatus === 404) {
          clearPolling();
          setLoadingState('failed');
          setError('Job not found on server or expired.');
          return;
        }

        // Unauthorized or forbidden
        if (httpStatus === 401 || httpStatus === 403) {
          clearPolling();
          setLoadingState('failed');
          setError('Authentication error while monitoring job status.');
          return;
        }

        // Transient network blip vs persistent outage
        if (consecutiveErrorsRef.current < 4) {
          setNetworkWarning('Temporary network connection issue. Re-attempting...');
        } else {
          clearPolling();
          setNetworkWarning(null);
          setLoadingState('failed');
          setError('Network connection lost while tracking job status. You can safely check status again below.');
        }
      }
    }, 1500);
  }, [clearPolling, setJobSafe]);

  /**
   * Submits a resume file for parsing.
   * Edge Case 2: Prevents duplicate submissions and concurrent requests.
   * Edge Case 1: Validates job ID returned by server.
   */
  const upload = useCallback(async (file, options = {}) => {
    // Edge Case 2: Concurrency guard - prevent multiple clicks causing duplicate requests
    if (isUploadingRef.current) {
      console.warn('Upload already in flight, ignoring duplicate request.');
      return;
    }

    if (!file) {
      setError('Please provide a valid resume file to upload.');
      return;
    }

    // Cache file and options for safe retry (Edge Case 8)
    cachedFileRef.current = file;
    cachedOptionsRef.current = options;

    isUploadingRef.current = true;
    setLoadingState('uploading');
    setError(null);
    setNetworkWarning(null);
    setCandidate(null);
    clearPolling();
    abortInFlight();

    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const { data } = await uploadResume(file, options.webhookUrl, options.priority, {
        signal: controller.signal,
      });

      // Edge Case 1: Validate Job ID returned by server
      const returnedJobId = data?.job_id || data?.id;
      const isCompleteImmediate = (data?.status || '').toLowerCase() === 'completed';

      if (!isCompleteImmediate && (!returnedJobId || !isValidJobId(returnedJobId))) {
        throw new Error('Server accepted file but failed to return a valid Job ID.');
      }

      activeJobIdRef.current = returnedJobId ? String(returnedJobId).trim() : null;
      setJobSafe(data, ++requestSeqRef.current);

      if (isCompleteImmediate) {
        setLoadingState('completed');
        if (data.candidate_id) {
          try {
            const cRes = await getCandidate(data.candidate_id);
            setCandidate(cRes.data);
          } catch (e) {
            console.warn('Could not fetch candidate:', e);
          }
        }
      } else {
        pollJobStatus(returnedJobId);
      }

      return data;
    } catch (err) {
      if (err.name === 'CanceledError' || err.code === 'ERR_CANCELED') {
        return;
      }
      setLoadingState('failed');
      const msg = extractErrorMessage(err, 'Failed to upload and start parsing job.');
      setError(msg);
      throw err;
    } finally {
      isUploadingRef.current = false;
    }
  }, [clearPolling, abortInFlight, pollJobStatus, setJobSafe]);

  /**
   * Safe retry behavior (Edge Case 8):
   * 1. If an existing job_id is already present, it safely queries the existing job status
   *    WITHOUT re-uploading the file and creating a duplicate job on the backend.
   * 2. If no job_id exists (e.g., initial upload failed before receiving job_id), it safely re-uploads.
   * 3. Prevents duplicate requests during retry.
   */
  const retry = useCallback(async (forceNewUpload = false) => {
    // Edge Case 2: Duplicate click guard
    if (isUploadingRef.current || loadingState === 'retrying') {
      return;
    }

    const currentJobId = job?.job_id || activeJobIdRef.current;

    // Path A: If we already have a job ID and user didn't explicitly force a new upload,
    // re-query the existing job without creating a duplicate job on the backend!
    if (!forceNewUpload && currentJobId && isValidJobId(currentJobId)) {
      setLoadingState('retrying');
      setError(null);
      setNetworkWarning(null);
      consecutiveErrorsRef.current = 0;

      try {
        const res = await getParseStatus(currentJobId);
        const currentJob = res.data;
        setJobSafe(currentJob, ++requestSeqRef.current);

        const currentStatus = (currentJob.status || '').toLowerCase();
        if (currentStatus === 'completed') {
          if (currentJob.candidate_id) {
            try {
              const cRes = await getCandidate(currentJob.candidate_id);
              setCandidate(cRes.data);
            } catch (e) {}
          }
        } else if (currentStatus === 'failed') {
          setError(currentJob.error || 'Parsing pipeline failed.');
        } else {
          // Resume polling the existing job
          pollJobStatus(currentJobId);
        }
        return;
      } catch (err) {
        // If 404, the job no longer exists on the server, so fall through to re-upload
        if (err.response?.status !== 404) {
          setLoadingState('failed');
          setError(extractErrorMessage(err, 'Unable to retrieve job status.'));
          return;
        }
      }
    }

    // Path B: Safe re-upload using cached file without forcing user to re-browse
    if (cachedFileRef.current) {
      return upload(cachedFileRef.current, cachedOptionsRef.current);
    } else {
      setError('No file available to retry. Please select a resume file.');
    }
  }, [job, loadingState, upload, pollJobStatus, setJobSafe]);

  /**
   * Resets the entire hook state cleanly
   */
  const reset = useCallback(() => {
    clearPolling();
    abortInFlight();
    isUploadingRef.current = false;
    activeJobIdRef.current = null;
    cachedFileRef.current = null;
    cachedOptionsRef.current = {};
    consecutiveErrorsRef.current = 0;
    setJob(null);
    setCandidate(null);
    setError(null);
    setNetworkWarning(null);
    setLoadingState('idle');
  }, [clearPolling, abortInFlight]);

  // Derived properties for UI consumption
  const uploading = loadingState === 'uploading';
  const isProcessing = ['uploading', 'queued', 'processing', 'retrying'].includes(loadingState);

  return {
    upload,
    retry,
    reset,
    uploading,
    isProcessing,
    loadingState,
    job,
    candidate,
    error,
    networkWarning,
    pollJobStatus,
  };
}