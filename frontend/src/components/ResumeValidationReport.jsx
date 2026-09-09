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
    <div
      style={{
        background: '#ffffff',
        border: '1px solid #e4e4e7',
        borderRadius: '16px',
        overflow: 'hidden',
        boxShadow: '0 4px 20px rgba(0, 0, 0, 0.03)',
        marginTop: '1.25rem',
      }}
    >
      {/* Header Bar */}
      <div
        style={{
          padding: '1.25rem 1.5rem',
          background: quality_score < 60 ? 'linear-gradient(135deg, #fff1f2 0%, #ffffff 100%)' : 'linear-gradient(135deg, #f8fafc 0%, #ffffff 100%)',
          borderBottom: '1px solid #e4e4e7',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: '1rem',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {/* Quality Score Ring Box */}
          <div
            style={{
              width: 54,
              height: 54,
              borderRadius: '14px',
              background: '#ffffff',
              border: `2px solid ${getScoreColor(quality_score)}`,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 2px 8px rgba(0,0,0,0.05)',
            }}
          >
            <span style={{ fontSize: '1.15rem', fontWeight: 900, color: getScoreColor(quality_score), lineHeight: 1 }}>
              {quality_score}
            </span>
            <span style={{ fontSize: '0.625rem', fontWeight: 600, color: '#71717a', textTransform: 'uppercase' }}>
              Score
            </span>
          </div>

          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', flexWrap: 'wrap' }}>
              <h4 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 800, color: '#18181b' }}>
                Resume Quality & ATS Validation Report
              </h4>
              {getStatusBadge()}
            </div>
            <p style={{ margin: '0.2rem 0 0', fontSize: '0.825rem', color: '#71717a' }}>
              {passed_checks} of {total_checks} quality criteria passed • {issues.length} item(s) flagged for review
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.35rem',
            background: 'transparent',
            border: '1px solid #d4d4d8',
            borderRadius: '8px',
            padding: '0.4rem 0.75rem',
            fontSize: '0.8rem',
            fontWeight: 600,
            color: '#3f3f46',
            cursor: 'pointer',
          }}
        >
          <span>{expanded ? 'Hide Details' : 'View Audit Details'}</span>
          {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
        </button>
      </div>

      {expanded && (
        <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          {/* Auto-Corrections Banner (if any) */}
          {auto_fixes_applied && auto_fixes_applied.length > 0 && (
            <div
              style={{
                background: '#f0fdf4',
                border: '1px solid #bbf7d0',
                borderRadius: '12px',
                padding: '1rem 1.25rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#15803d', fontWeight: 700, fontSize: '0.875rem' }}>
                <Wrench size={16} />
                <span>Auto-Corrections Applied During Parsing ({auto_fixes_applied.length})</span>
              </div>
              <p style={{ fontSize: '0.8rem', color: '#166534', margin: '0.35rem 0 0.65rem' }}>
                Our intelligence pipeline automatically cleaned and standardized irregular text elements:
              </p>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                {auto_fixes_applied.map((fix, idx) => (
                  <span
                    key={idx}
                    style={{
                      background: '#ffffff',
                      border: '1px solid #86efac',
                      color: '#14532d',
                      fontSize: '0.775rem',
                      fontWeight: 600,
                      padding: '0.25rem 0.65rem',
                      borderRadius: '6px',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '0.3rem',
                    }}
                  >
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
              <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#71717a', textTransform: 'uppercase', letterSpacing: '0.04em', display: 'block', marginBottom: '0.65rem' }}>
                Audit Findings & Detected Irregularities
              </span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
                {issues.map((issue, idx) => {
                  const isCritical = issue.severity === 'critical';
                  const isWarning = issue.severity === 'warning';
                  const borderColor = isCritical ? '#fca5a5' : isWarning ? '#fed7aa' : '#e4e4e7';
                  const bg = isCritical ? '#fff5f5' : isWarning ? '#fffbeb' : '#fafafa';
                  const badgeColor = isCritical ? '#dc2626' : isWarning ? '#d97706' : '#2563eb';

                  return (
                    <div
                      key={idx}
                      style={{
                        padding: '0.85rem 1rem',
                        borderRadius: '10px',
                        border: `1px solid ${borderColor}`,
                        background: bg,
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '0.35rem',
                      }}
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
                          <span style={{ fontWeight: 700, fontSize: '0.85rem', color: '#18181b' }}>
                            {issue.message}
                          </span>
                        </div>
                        <span
                          style={{
                            fontSize: '0.7rem',
                            fontWeight: 800,
                            textTransform: 'uppercase',
                            letterSpacing: '0.04em',
                            padding: '0.15rem 0.5rem',
                            borderRadius: '4px',
                            background: '#ffffff',
                            color: badgeColor,
                            border: `1px solid ${borderColor}`,
                          }}
                        >
                          {issue.severity}
                        </span>
                      </div>
                      {issue.suggestion && (
                        <p style={{ margin: 0, fontSize: '0.8rem', color: '#52525b', paddingLeft: '1.5rem' }}>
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
            <div
              style={{
                background: '#fafafa',
                borderRadius: '12px',
                border: '1px solid #e4e4e7',
                padding: '1rem 1.25rem',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#27272a', fontWeight: 700, fontSize: '0.85rem', marginBottom: '0.5rem' }}>
                <Lightbulb size={16} color="#d97706" />
                <span>Actionable ATS Optimization Tips:</span>
              </div>
              <ul style={{ margin: 0, paddingLeft: '1.25rem', fontSize: '0.825rem', color: '#52525b', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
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
