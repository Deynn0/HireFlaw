import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import CircuitBackground from './components/CircuitBackground';
import Dashboard from './pages/Dashboard';
import UploadResume from './pages/UploadResume';
import Candidates from './pages/Candidates';
import CandidateDetails from './pages/CandidateDetails';
import JobMatching from './pages/JobMatching';
import SkillTaxonomy from './pages/SkillTaxonomy';
import ProcessingJobs from './pages/ProcessingJobs';
import Footer from './components/Footer';

export default function App() {
  return (
    <div className="hireflow-root">
      {/* Global Clerk-style Tech & Circuit Vector Background across all pages */}
      <CircuitBackground />

      {/* Navigation Header */}
      <Navbar />

      {/* Main Content Area */}
      <div className="site-content">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<UploadResume />} />
          <Route path="/candidates" element={<Candidates />} />
          <Route path="/candidates/:id" element={<CandidateDetails />} />
          <Route path="/matching" element={<JobMatching />} />
          <Route path="/skills" element={<SkillTaxonomy />} />
          <Route path="/jobs" element={<ProcessingJobs />} />
        </Routes>
      </div>

      {/* Footer */}
      <Footer />
    </div>
  );
}