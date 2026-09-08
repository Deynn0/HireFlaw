import React, { useState } from 'react';

export default function AnnouncementBar() {
  const [visible, setVisible] = useState(true);

  if (!visible) return null;

  return (
    <aside className="announcement-bar" aria-label="Announcement">
      <div className="announcement-content">
        <span>Clerk raises $50m Series C</span>
        <a 
          href="#learn-more" 
          className="announcement-link"
          onClick={(e) => {
            e.preventDefault();
            // placeholder link action or alert
            console.log('Learn more clicked');
          }}
        >
          Learn more &gt;
        </a>
      </div>
      <button 
        type="button" 
        className="announcement-close" 
        onClick={() => setVisible(false)}
        aria-label="Dismiss announcement"
      >
        ×
      </button>
    </aside>
  );
}
