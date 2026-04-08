import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

const ResetPassword = () => {
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleReset = (e) => {
    e.preventDefault();
    if (password !== confirmPassword) { setError('Passwords do not match'); return; }
    if (password.length < 8) { setError('Password must be at least 8 characters'); return; }
    navigate('/login');
  };

  return (
    <div className="relative flex h-full min-h-screen w-full flex-col bg-[#f5f8f7] font-[Inter]">
      <div className="flex items-center p-4"><Link to="/verify-success" className="text-[#1a2e23] flex size-12 shrink-0 items-center"><span className="material-symbols-outlined">arrow_back</span></Link><h2 className="text-[#1a2e23] text-lg font-bold flex-1 text-center pr-12">New Password</h2></div>
      <div className="flex flex-col items-center px-6 pt-8 pb-4">
        <div className="w-20 h-20 bg-[#0df26c]/20 rounded-xl flex items-center justify-center mb-6"><span className="material-symbols-outlined text-[#065f46] text-5xl">password</span></div>
        <h1 className="text-[#1a2e23] text-3xl font-bold text-center">Create New Password</h1>
        <p className="text-slate-600 mt-2 text-center">Your new password must be different from previous passwords.</p>
      </div>
      <form onSubmit={handleReset} className="max-w-[480px] w-full mx-auto px-6 space-y-4">
        {error && <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl">{error}</div>}
        <div className="flex flex-col w-full"><p className="text-[#1a2e23] text-sm font-semibold pb-2">New Password</p><input className="flex w-full rounded-xl text-[#1a2e23] focus:outline-0 focus:ring-2 focus:ring-[#0df26c]/50 border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base transition-all" placeholder="Min 8 characters" type="password" value={password} onChange={e=>setPassword(e.target.value)} required /></div>
        <div className="flex flex-col w-full"><p className="text-[#1a2e23] text-sm font-semibold pb-2">Confirm Password</p><input className="flex w-full rounded-xl text-[#1a2e23] focus:outline-0 focus:ring-2 focus:ring-[#0df26c]/50 border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base transition-all" placeholder="Re-enter password" type="password" value={confirmPassword} onChange={e=>setConfirmPassword(e.target.value)} required /></div>
        <button type="submit" className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98] mt-4">Reset Password</button>
      </form>
    </div>
  );
};

export default ResetPassword;
