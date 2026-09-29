import React, { useState } from 'react';
import {
  ShieldAlert,
  ShieldCheck,
  AlertTriangle,
  CheckCircle2,
  Info,
  Wrench,
  ChevronDown,
  ChevronUp,
  Sparkles,
  Lightbulb,
} from 'lucide-react';

export default function ResumeValidationReport({ validation }) {
  const [expanded, setExpanded] = useState(true);

  if (!validation || typeof validation !== 'object') {
    return null;
  }

  const {
    quality_score = 80,
    status = 'verified',
    passed_checks = 6,
    total_checks = 7,
    issues = [],
    auto_fixes_applied = [],
    recommendations = [],
  } = validation;

  const getScoreColor = (score) => {
    if (score >= 80) return '#16a34a';
    if (score >= 60) return '#d97706';
    return '#dc2626';
  };

  const getStatusBadge = () => {
    if (status === 'verified') {
      return (
        <span
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.35rem',
            background: '#dcfce7',
            color: '#15803d',
            padding: '0.3rem 0.75rem',
            borderRadius: '9999px',
            fontSize: '0.8rem',
            fontWeight: 700,
          }}
        >
          <ShieldCheck size={14} />
          ATS Verified & Ready
        </span>
      );
    }
    if (status === 'needs_review') {
      return (
        <span
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.35rem',
            background: '#fef2f2',
            color: '#b91c1c',
            padding: '0.3rem 0.75rem',
            borderRadius: '9999px',
            fontSize: '0.8rem',
            fontWeight: 700,
            border: '1px solid #fecaca',
          }}
        >
          <ShieldAlert size={14} />
          Needs Review (Draft / Formatting Issues)
        </span>
      );
    }
    return (
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.35rem',
          background: '#fef3c7',
          color: '#b45309',
          padding: '0.3rem 0.75rem',
          borderRadius: '9999px',
          fontSize: '0.8rem',
          fontWeight: 700,
        }}
      >
        <AlertTriangle size={14} />
        Formatting Warnings
      </span>
    );
  };

  return (
    <div className="val-report-container">
      {/* Header Bar */}
      <div className={`val-report-header ${quality_score < 60 ? 'low-score' : ''}`}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {/* Quality Score Ring Box */}
          <div
            className="val-score-ring"
            style={{ borderColor: getScoreColor(quality_score) }}
          >
            <span
              className="val-score-num"
              style={{ color: getScoreColor(quality_score) }}
            >
              {quality_score}
            </span>
            <span className="val-score-label">
              Score
            </span>
          </div>

          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', flexWrap: 'wrap' }}>
              <h4 className="val-report-title">
                Resume Quality & ATS Validation Report
              </h4>
              {getStatusBadge()}
            </div>
            <p className="val-report-sub">
              {passed_checks} of {total_checks} quality criteria passed • {issues.length} item(s) flagged for review
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          className="val-report-toggle-btn"
        >
          <span>{expanded ? 'Hide Details' : 'View Audit Details'}</span>
          {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>
      </div>

      {expanded && (
        <div className="val-report-body">
          {/* Auto-Corrections Banner (if any) */}
          {auto_fixes_applied && auto_fixes_applied.length > 0 && (
            <div className="val-autofix-banner">
              <div className="val-autofix-header">
                <Wrench size={16} />
                <span>Auto-Corrections Applied During Parsing ({auto_fixes_applied.length})</span>
              </div>
              <p className="val-autofix-desc">
                Our intelligence pipeline automatically cleaned and standardized irregular text elements:
              </p>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                {auto_fixes_applied.map((fix, idx) => (
                  <span key={idx} className="val-autofix-pill">
                    <CheckCircle2 size={12} color="#16a34a" />
                    {fix}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Flagged Audit Issues List */}
          {issues && issues.length > 0 && (
            <div>
              <span className="val-section-title">
                Audit Findings & Detected Irregularities
              </span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                {issues.map((issue, idx) => {
                  const isCritical = issue.severity === 'critical';
                  const isWarning = issue.severity === 'warning';
                  const badgeColor = isCritical ? '#dc2626' : isWarning ? '#d97706' : '#2563eb';

                  return (
                    <div
                      key={idx}
                      className={`val-issue-card val-issue-${issue.severity}`}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem', flexWrap: 'wrap' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          {isCritical ? (
                            <AlertTriangle size={16} color="#dc2626" />
                          ) : isWarning ? (
                            <AlertTriangle size={16} color="#d97706" />
                          ) : (
                            <Info size={16} color="#2563eb" />
                          )}
                          <span className="val-issue-title">
                            {issue.message}
                          </span>
                        </div>
                        <span
                          className="val-issue-badge"
                          style={{ color: badgeColor }}
                        >
                          {issue.severity}
                        </span>
                      </div>
                      {issue.suggestion && (
                        <p className="val-issue-suggestion">
                          💡 <strong>Recommendation:</strong> {issue.suggestion}
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Actionable Recommendations Checklist */}
          {recommendations && recommendations.length > 0 && (
            <div className="val-recommendations-box">
              <div className="val-recommendations-header">
                <Lightbulb size={16} color="#d97706" />
                <span>Actionable ATS Optimization Tips:</span>
              </div>
              <ul className="val-recommendations-list">
                {recommendations.map((rec, idx) => (
                  <li key={idx}>{rec}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
