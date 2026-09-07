import React from 'react';
import ProcessingStatus from '../components/ProcessingStatus';

export default function ProcessingJobs() {
  return (
    <div className="page">
      <h1 className="page-title">Processing Jobs</h1>
      <ProcessingStatus jobs={[]} />
    </div>
  );
}