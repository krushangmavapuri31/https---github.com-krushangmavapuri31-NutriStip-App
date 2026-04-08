import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';

// ── Auth Screens ──
import LoginScreen from './pages/LoginScreen';
import SignupScreen from './pages/SignupScreen';
import ForgotPassword from './pages/ForgotPassword';
import VerificationCode from './pages/VerificationCode';
import VerificationSuccess from './pages/VerificationSuccess';
import ResetPassword from './pages/ResetPassword';

// ── Core Screens ──
import Dashboard from './pages/Dashboard';
import DailyMealPlan from './pages/DailyMealPlan';
import AIMealScanner from './pages/AIMealScanner';
import RecipeDetails from './pages/RecipeDetails';
import CommunityFeed from './pages/CommunityFeed';
import UserProfile from './pages/UserProfile';

// ── Premium / Subscription Screens ──
import ProSubscription from './pages/ProSubscription';
import Checkout from './pages/Checkout';
import WelcomePro from './pages/WelcomePro';
import StudentVerification from './pages/StudentVerification';

const App = () => {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="max-w-[480px] mx-auto min-h-screen relative shadow-2xl shadow-slate-300/50">
          <Routes>
            {/* ── Default ── */}
            <Route path="/" element={<Navigate to="/dashboard" replace />} />

            {/* ── Auth Flow (4 screens) ── */}
            <Route path="/login" element={<LoginScreen />} />
            <Route path="/signup" element={<SignupScreen />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/verify-code" element={<VerificationCode />} />
            <Route path="/verify-success" element={<VerificationSuccess />} />
            <Route path="/reset-password" element={<ResetPassword />} />

            {/* ── Core App (6 screens) ── */}
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/meal-plan" element={<DailyMealPlan />} />
            <Route path="/scanner" element={<AIMealScanner />} />
            <Route path="/recipe/:id" element={<RecipeDetails />} />
            <Route path="/community" element={<CommunityFeed />} />
            <Route path="/profile" element={<UserProfile />} />

            {/* ── Premium / Subscription (4 screens) ── */}
            <Route path="/pro" element={<ProSubscription />} />
            <Route path="/checkout" element={<Checkout />} />
            <Route path="/welcome-pro" element={<WelcomePro />} />
            <Route path="/student-verification" element={<StudentVerification />} />

            {/* ── 404 ── */}
            <Route path="*" element={
              <div className="min-h-screen bg-[#f5f8f7] flex flex-col items-center justify-center p-10 font-[Inter]">
                <span className="material-symbols-outlined text-6xl text-[#0df26c] mb-4">explore_off</span>
                <h1 className="text-2xl font-bold text-slate-800 mb-2">Page Not Found</h1>
                <p className="text-slate-500 text-sm mb-6">This screen is coming soon.</p>
                <a href="/dashboard" className="bg-[#0df26c] text-[#1a2e23] px-6 py-3 rounded-xl font-bold">Go Home</a>
              </div>
            } />
          </Routes>
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
};

export default App;
