import { useState, useCallback, useRef, useEffect } from 'react';
import { uploadResume, getParseStatus } from '../services/resumeApi';
import { getCandidate } from '../services/candidateApi';

export function useResumeUpload() {
  const [uploading, setUploading] = useState(false);
  const [job, setJob] = useState(null);
  const [candidate, setCandidate] = useState(null);
  const [error, setError] = useState(null);
  const pollTimerRef = useRef(null);

  const clearPolling = useCallback(() => {
    if (pollTimerRef.current) {
      clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  }, []);

  useEffect(() => {
    return () => clearPolling();
  }, [clearPolling]);

  const pollJobStatus = useCallback((jobId) => {
    clearPolling();
    let pollCount = 0;
    const maxPolls = 60; // 90 seconds max

    pollTimerRef.current = setInterval(async () => {
      pollCount++;
      try {
        const res = await getParseStatus(jobId);
        const currentJob = res.data;
        setJob(currentJob);

        if (currentJob.status === 'completed') {
          clearPolling();
          if (currentJob.candidate_id) {
            try {
              const cRes = await getCandidate(currentJob.candidate_id);
              setCandidate(cRes.data);
            } catch (cErr) {
              console.warn('Could not fetch candidate details immediately:', cErr);
            }
          }
        } else if (currentJob.status === 'failed') {
          clearPolling();
          setError(currentJob.error || 'Parsing pipeline failed.');
        }

        if (pollCount >= maxPolls) {
          clearPolling();
          setError('Parsing timed out. Please check Processing Jobs.');
        }
      } catch (err) {
        console.error('Error polling parse status:', err);
      }
    }, 1500);
  }, [clearPolling]);

  const upload = useCallback(async (file, options = {}) => {
    setUploading(true);
    setError(null);
    setCandidate(null);
    clearPolling();

    try {
      const { data } = await uploadResume(file, options.webhookUrl, options.priority);
      setJob(data);

      if (data.status === 'completed') {
        if (data.candidate_id) {
          try {
            const cRes = await getCandidate(data.candidate_id);
            setCandidate(cRes.data);
          } catch (e) {}
        }
      } else {
        pollJobStatus(data.job_id);
      }
      return data;
    } catch (err) {
      const msg = err.response?.data?.detail || err.message || 'Upload failed';
      setError(msg);
      throw err;
    } finally {
      setUploading(false);
    }
  }, [pollJobStatus, clearPolling]);

  const reset = useCallback(() => {
    clearPolling();
    setUploading(false);
    setJob(null);
    setCandidate(null);
    setError(null);
  }, [clearPolling]);

  return { upload, uploading, job, candidate, error, reset };
}