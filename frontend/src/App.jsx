import React from 'react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';
import Dashboard from './pages/Dashboard';
import UploadResume from './pages/UploadResume';
import Candidates from './pages/Candidates';
import CandidateDetails from './pages/CandidateDetails';
import JobMatching from './pages/JobMatching';
import SkillTaxonomy from './pages/SkillTaxonomy';
import ProcessingJobs from './pages/ProcessingJobs';

export default function App() {
  return (
    <div className="app-layout">
      <Navbar />
      <div className="app-body">
        <Sidebar />
        <main className="app-main">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/upload" element={<UploadResume />} />
            <Route path="/candidates" element={<Candidates />} />
            <Route path="/candidates/:id" element={<CandidateDetails />} />
            <Route path="/matching" element={<JobMatching />} />
            <Route path="/skills" element={<SkillTaxonomy />} />
            <Route path="/jobs" element={<ProcessingJobs />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}