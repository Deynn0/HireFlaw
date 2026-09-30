import React from 'react';
import { useTheme } from '../context/ThemeContext';

export default function CircuitBackground() {
  const { isDark } = useTheme();

  return (
    <div className={`clerk-circuit-wrapper pointer-events-none absolute inset-0 overflow-hidden ${isDark ? 'is-dark' : 'is-light'}`} aria-hidden="true">
      {/* Ambient ethereal tech glow behind circuits in dark mode */}
      <div className="clerk-circuit-dark-glow" />

      <div className="clerk-circuit-canvas absolute inset-0">
        {/* Left half */}
        <div className="clerk-circuit-half clerk-circuit-left">
          {/* Light Mode Assets */}
          <img
            src="/images/circuit-lines.webp"
            alt=""
            className="clerk-circuit-img clerk-lines clerk-lines-light"
            loading="eager"
            decoding="async"
          />
          <img
            src="/images/circuit-components.webp"
            alt=""
            className="clerk-circuit-img clerk-components clerk-components-light"
            loading="eager"
            decoding="async"
          />

          {/* Dark Mode Assets */}
          <img
            src="/images/circuit-lines-dark.webp"
            alt=""
            className="clerk-circuit-img clerk-lines clerk-lines-dark"
            loading="eager"
            decoding="async"
          />
          <img
            src="/images/circuit-components-dark.webp"
            alt=""
            className="clerk-circuit-img clerk-components clerk-components-dark"
            loading="eager"
            decoding="async"
          />
        </div>

        {/* Right half (mirrored horizontally) */}
        <div className="clerk-circuit-half clerk-circuit-right">
          {/* Light Mode Assets */}
          <img
            src="/images/circuit-lines.webp"
            alt=""
            className="clerk-circuit-img clerk-lines clerk-lines-light"
            loading="eager"
            decoding="async"
          />
          <img
            src="/images/circuit-components.webp"
            alt=""
            className="clerk-circuit-img clerk-components clerk-components-light"
            loading="eager"
            decoding="async"
          />

          {/* Dark Mode Assets */}
          <img
            src="/images/circuit-lines-dark.webp"
            alt=""
            className="clerk-circuit-img clerk-lines clerk-lines-dark"
            loading="eager"
            decoding="async"
          />
          <img
            src="/images/circuit-components-dark.webp"
            alt=""
            className="clerk-circuit-img clerk-components clerk-components-dark"
            loading="eager"
            decoding="async"
          />
        </div>
      </div>

      {/* Radial gradient overlay for seamless blending */}
      <div className="clerk-circuit-gradient-overlay" />
    </div>
  );
}
