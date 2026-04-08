import React from 'react';
import { Link } from 'react-router-dom';

const VerificationSuccess = () => (
  <div className="relative flex h-full min-h-screen w-full flex-col items-center justify-center bg-[#f5f8f7] font-[Inter] px-6">
    <div className="flex flex-col items-center text-center">
      <div className="w-24 h-24 bg-[#0df26c]/20 rounded-full flex items-center justify-center mb-6 animate-bounce">
        <span className="material-symbols-outlined text-[#0df26c] text-6xl" style={{fontVariationSettings:"'FILL' 1"}}>check_circle</span>
      </div>
      <h1 className="text-3xl font-bold text-[#1a2e23] mb-2">Verified!</h1>
      <p className="text-slate-600 mb-8 max-w-sm">Your email has been successfully verified. You can now reset your password.</p>
      <Link to="/reset-password" className="w-full max-w-sm bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98] text-center block">
        Set New Password
      </Link>
      <Link to="/login" className="mt-4 text-[#065f46] text-sm font-bold hover:underline">← Back to Login</Link>
    </div>
  </div>
);

export default VerificationSuccess;
