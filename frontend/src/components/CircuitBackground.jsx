import React from 'react';

export default function CircuitBackground() {
  return (
    <div className="clerk-circuit-wrapper pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
      <div className="clerk-circuit-canvas absolute inset-0">
        {/* Left half */}
        <div className="clerk-circuit-half clerk-circuit-left">
          <img
            src="/images/circuit-lines.webp"
            alt=""
            className="clerk-circuit-img clerk-lines"
            loading="eager"
            decoding="async"
          />
          <img
            src="/images/circuit-components.webp"
            alt=""
            className="clerk-circuit-img clerk-components"
            loading="eager"
            decoding="async"
          />
        </div>

        {/* Right half (mirrored horizontally) */}
        <div className="clerk-circuit-half clerk-circuit-right">
          <img
            src="/images/circuit-lines.webp"
            alt=""
            className="clerk-circuit-img clerk-lines"
            loading="eager"
            decoding="async"
          />
          <img
            src="/images/circuit-components.webp"
            alt=""
            className="clerk-circuit-img clerk-components"
            loading="eager"
            decoding="async"
          />
        </div>
      </div>

      {/* Subtle radial gradient overlay for seamless blending like clerk.com */}
      <div className="clerk-circuit-gradient-overlay" />
    </div>
  );
}
