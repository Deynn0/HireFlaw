import React, { useEffect, useState } from 'react';
import ProcessingStatus from '../components/ProcessingStatus';
import api from '../services/api';
import Loading from '../components/Loading';

export default function ProcessingJobs() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/parse')
      .then(r => setJobs(r.data.map(j => ({ id: j.job_id, status: j.status }))))
      .catch(err => console.error('Error fetching jobs:', err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <h1 className="page-title">Processing Jobs</h1>
      {loading ? <Loading /> : <ProcessingStatus jobs={jobs} />}
    </div>
  );
}