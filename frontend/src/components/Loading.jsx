import React from 'react';

export default function Loading({ message = 'Loading…' }) {
  return (
    <div className="loading-container">
      <div className="spinner" />
      <p>{message}</p>
    </div>
  );
}