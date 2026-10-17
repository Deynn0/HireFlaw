import React from 'react';
import { CheckCircle2, Clock, AlertCircle, Loader2 } from 'lucide-react';
import { Link } from 'react-router-dom';

export function ProcessingStatusBadge({ status, size = 'md' }) {
  const normStatus = (status || 'queued').toLowerCase();

  if (normStatus === 'completed' || normStatus === 'done') {
    return (
      <span className="jobs-status-pill completed">
        <CheckCircle2 className={size === 'sm' ? 'w-3 h-3 text-emerald-600' : 'w-3.5 h-3.5 text-emerald-600'} />
        <span>Completed</span>
      </span>
    );
  }

  if (normStatus === 'processing' || normStatus === 'running') {
    return (
      <span className="jobs-status-pill processing">
        <Loader2 className={`${size === 'sm' ? 'w-3 h-3' : 'w-3.5 h-3.5'} text-blue-600 animate-spin`} />
        <span>Processing</span>
      </span>
    );
  }

  if (normStatus === 'failed' || normStatus === 'error') {
    return (
      <span className="jobs-status-pill failed">
        <AlertCircle className={size === 'sm' ? 'w-3 h-3 text-red-600' : 'w-3.5 h-3.5 text-red-600'} />
        <span>Failed</span>
      </span>
    );
  }

  if (normStatus === 'retrying') {
    return (
      <span className="jobs-status-pill processing" style={{ background: '#fffbeb', borderColor: '#fde68a', color: '#b45309' }}>
        <Loader2 className={`${size === 'sm' ? 'w-3 h-3' : 'w-3.5 h-3.5'} text-amber-600 animate-spin`} />
        <span>Retrying</span>
      </span>
    );
  }

  return (
    <span className="jobs-status-pill queued">
      <Clock className={size === 'sm' ? 'w-3 h-3 text-amber-600' : 'w-3.5 h-3.5 text-amber-600'} />
      <span>Queued</span>
    </span>
  );
}

export default function ProcessingStatus({ jobs = [], onSelectJob }) {
  if (!jobs?.length) {
    return (
      <div className="jobs-empty-state">
        <div className="jobs-empty-icon-wrap">
          <Clock className="w-8 h-8 text-zinc-400" />
        </div>
        <h3 className="font-semibold text-zinc-900 mb-1">No Active Tasks</h3>
        <p className="text-zinc-500 text-sm max-w-sm mb-4">
          All resume parsing operations have settled. Upload a new resume to trigger the extraction pipeline.
        </p>
        <Link to="/upload" className="jobs-btn-primary">
          Upload Resume
        </Link>
      </div>
    );
  }

  return (
    <div className="jobs-card-shell">
      <div className="jobs-table-wrap">
        <table className="jobs-table">
          <thead>
            <tr>
              <th>Job / File</th>
              <th>Status</th>
              <th>Candidate</th>
              <th>Processing Time</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((j) => {
              const jid = j.job_id || j.id;
              const ext = (j.file_type || (j.filename?.split('.').pop()) || 'PDF').toLowerCase();
              return (
                <tr key={jid} onClick={() => onSelectJob && onSelectJob(j)} style={{ cursor: onSelectJob ? 'pointer' : 'default' }}>
                  <td>
                    <div className="jobs-file-cell">
                      <div className={`jobs-file-icon-badge ${ext}`}>
                        {ext.toUpperCase()}
                      </div>
                      <div>
                        <div className="jobs-file-title">
                          {j.filename || `resume_${String(jid).slice(0, 8)}.${ext}`}
                        </div>
                        <span className="jobs-id-badge">
                          {String(jid).slice(0, 8)}…{String(jid).slice(-4)}
                        </span>
                      </div>
                    </div>
                  </td>
                  <td>
                    <ProcessingStatusBadge status={j.status} />
                  </td>
                  <td>
                    <div className="jobs-candidate-cell">
                      {j.candidate_id ? (
                        <Link
                          to={`/candidates/${j.candidate_id}`}
                          className="jobs-candidate-name"
                          onClick={(e) => e.stopPropagation()}
                        >
                          {j.candidate_name || 'View Candidate Profile'}
                        </Link>
                      ) : (
                        <span className="text-zinc-400 text-xs italic">
                          {j.status === 'processing' ? 'Extracting...' : 'Pending Extraction'}
                        </span>
                      )}
                    </div>
                  </td>
                  <td>
                    <span className="text-xs font-medium text-zinc-600">
                      {j.processing_time_ms ? `${(j.processing_time_ms / 1000).toFixed(2)}s` : (j.estimated_seconds ? `~${j.estimated_seconds}s` : '—')}
                    </span>
                  </td>
                  <td>
                    <span className="text-xs text-zinc-500">
                      {j.created_at ? new Date(j.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' }) : 'Recent'}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}