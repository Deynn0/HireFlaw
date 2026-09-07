import { useState, useCallback } from 'react';
import { uploadResume } from '../services/resumeApi';

export function useResumeUpload() {
  const [uploading, setUploading] = useState(false);
  const [job, setJob] = useState(null);
  const [error, setError] = useState(null);

  const upload = useCallback(async (file, options = {}) => {
    setUploading(true);
    setError(null);
    try {
      const { data } = await uploadResume(file, options.webhookUrl, options.priority);
      setJob(data);
      return data;
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed');
      throw err;
    } finally {
      setUploading(false);
    }
  }, []);

  return { upload, uploading, job, error };
}