import React, { createContext, useContext, useState } from 'react';

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [notifications, setNotifications] = useState([]);
  const [processingJobs, setProcessingJobs] = useState([]);

  const addNotification = (msg, type = 'info') => {
    const id = Date.now();
    setNotifications(prev => [...prev, { id, msg, type }]);
    setTimeout(() => setNotifications(prev => prev.filter(n => n.id !== id)), 4000);
  };

  return (
    <AppContext.Provider value={{ notifications, addNotification, processingJobs, setProcessingJobs }}>
      {children}
    </AppContext.Provider>
  );
}

export const useApp = () => useContext(AppContext);