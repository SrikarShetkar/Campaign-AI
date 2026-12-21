import React from 'react';
import { Routes, Route } from 'react-router-dom';
import { AppLayout } from '../components/layout/AppLayout';

const Landing = React.lazy(() => import('../pages/Landing/Landing').then(m => ({ default: m.Landing })));
const Dashboard = React.lazy(() => import('../pages/Dashboard/Dashboard').then(m => ({ default: m.Dashboard })));
const CampaignGenerator = React.lazy(() => import('../pages/CampaignGenerator/CampaignGenerator').then(m => ({ default: m.CampaignGenerator })));
const CompetitorAnalyzer = React.lazy(() => import('../pages/CompetitorAnalyzer/CompetitorAnalyzer').then(m => ({ default: m.CompetitorAnalyzer })));
const SalesOptimizer = React.lazy(() => import('../pages/SalesOptimizer/SalesOptimizer').then(m => ({ default: m.SalesOptimizer })));
const AIProcessing = React.lazy(() => import('../pages/AIProcessing/AIProcessing').then(m => ({ default: m.AIProcessing })));
const CampaignResult = React.lazy(() => import('../pages/CampaignResult/CampaignResult').then(m => ({ default: m.CampaignResult })));
const CampaignComparison = React.lazy(() => import('../pages/CampaignComparison/CampaignComparison').then(m => ({ default: m.CampaignComparison })));
const TrendIntelligence = React.lazy(() => import('../pages/TrendIntelligence/TrendIntelligence').then(m => ({ default: m.TrendIntelligence })));
const CampaignHistory = React.lazy(() => import('../pages/CampaignHistory/CampaignHistory').then(m => ({ default: m.CampaignHistory })));
const BrandGuidelines = React.lazy(() => import('../pages/BrandGuidelines/BrandGuidelines').then(m => ({ default: m.BrandGuidelines })));
const KnowledgeBase = React.lazy(() => import('../pages/KnowledgeBase/KnowledgeBase').then(m => ({ default: m.KnowledgeBase })));
const Analytics = React.lazy(() => import('../pages/Analytics/Analytics').then(m => ({ default: m.Analytics })));
const ExportCenter = React.lazy(() => import('../pages/ExportCenter/ExportCenter').then(m => ({ default: m.ExportCenter })));
const Settings = React.lazy(() => import('../pages/Settings/Settings').then(m => ({ default: m.Settings })));
const Profile = React.lazy(() => import('../pages/Profile/Profile').then(m => ({ default: m.Profile })));
const NotFound = React.lazy(() => import('../pages/NotFound/NotFound').then(m => ({ default: m.NotFound })));

export const AppRoutes = () => {
  return (
    <React.Suspense fallback={<p role="status" className="p-6">Loading page…</p>}>
    <Routes>
      {/* Public Landing Page */}
      <Route path="/" element={<Landing />} />

      {/* AI Processing Loading View */}
      <Route path="/processing" element={<AIProcessing />} />

      {/* Main App Layout Wrapper */}
      <Route element={<AppLayout />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/generator" element={<CampaignGenerator />} />
        <Route path="/competitor-analyzer" element={<CompetitorAnalyzer />} />
        <Route path="/sales-optimizer" element={<SalesOptimizer />} />
        <Route path="/result" element={<CampaignResult />} />
        <Route path="/comparison" element={<CampaignComparison />} />
        <Route path="/trends" element={<TrendIntelligence />} />
        <Route path="/history" element={<CampaignHistory />} />
        <Route path="/brand" element={<BrandGuidelines />} />
        <Route path="/knowledge" element={<KnowledgeBase />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/export" element={<ExportCenter />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="/profile" element={<Profile />} />
      </Route>

      {/* 404 Catch All */}
      <Route path="*" element={<NotFound />} />
    </Routes>
    </React.Suspense>
  );
};
