import React, { useState } from 'react';
import { Link } from 'react-router-dom';

const ForgotPassword = () => {
  const [email, setEmail] = useState('');
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <div className="relative flex h-full min-h-screen w-full flex-col bg-[#f5f8f7] font-[Inter]">
      <div className="flex items-center p-4 justify-between">
        <Link to="/login" className="text-[#1a2e23] flex size-12 shrink-0 items-center cursor-pointer">
          <span className="material-symbols-outlined">arrow_back</span>
        </Link>
        <h2 className="text-[#1a2e23] text-lg font-bold flex-1 text-center pr-12">Forgot Password</h2>
      </div>

      <div className="flex flex-col items-center px-6 pt-8 pb-4">
        <div className="w-20 h-20 bg-[#0df26c]/20 rounded-xl flex items-center justify-center mb-6">
          <span className="material-symbols-outlined text-[#065f46] text-5xl">lock_reset</span>
        </div>
        <h1 className="text-[#1a2e23] text-3xl font-bold text-center">Reset Password</h1>
        <p className="text-slate-600 mt-2 text-center max-w-sm">Enter your email address and we'll send you a code to reset your password.</p>
      </div>

      {!submitted ? (
        <form onSubmit={handleSubmit} className="max-w-[480px] w-full mx-auto px-6 space-y-4">
          <div className="flex flex-col w-full">
            <p className="text-[#1a2e23] text-sm font-semibold pb-2">Email Address</p>
            <input className="flex w-full rounded-xl text-[#1a2e23] focus:outline-0 focus:ring-2 focus:ring-[#0df26c]/50 border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base transition-all"
              placeholder="name@example.com" type="email" value={email} onChange={(e)=>setEmail(e.target.value)} required />
          </div>
          <button type="submit" className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all duration-300 active:scale-[0.98] mt-4">
            Send Reset Code
          </button>
        </form>
      ) : (
        <div className="max-w-[480px] w-full mx-auto px-6 text-center">
          <div className="bg-[#0df26c]/10 rounded-2xl p-6 border border-[#0df26c]/20">
            <span className="material-symbols-outlined text-[#0df26c] text-5xl mb-4" style={{fontVariationSettings:"'FILL' 1"}}>mark_email_read</span>
            <h3 className="font-bold text-lg mb-2">Check Your Email</h3>
            <p className="text-sm text-slate-500">We've sent a verification code to <strong>{email}</strong></p>
          </div>
          <Link to="/verify-code" className="inline-block mt-6 bg-[#0df26c] text-[#1a2e23] font-bold py-3 px-8 rounded-xl">Enter Code</Link>
        </div>
      )}

      <div className="mt-auto pb-10 px-6 text-center">
        <Link to="/login" className="text-[#065f46] text-sm font-bold hover:underline">← Back to Login</Link>
      </div>
    </div>
  );
};

export default ForgotPassword;
