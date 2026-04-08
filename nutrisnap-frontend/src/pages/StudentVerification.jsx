import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

const StudentVerification = () => {
  const [studentEmail, setStudentEmail] = useState('');
  const [university, setUniversity] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const navigate = useNavigate();

  const handleVerify = (e) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen">
      <header className="px-6 py-4 flex items-center gap-3">
        <Link to="/pro" className="flex items-center justify-center size-10 rounded-full bg-slate-200/50"><span className="material-symbols-outlined">arrow_back</span></Link>
        <h1 className="text-lg font-bold">Student Discount</h1>
      </header>

      <div className="px-6">
        <div className="bg-gradient-to-br from-[#0df26c]/10 to-[#065f46]/5 rounded-2xl p-6 border border-[#0df26c]/20 mb-6 text-center">
          <span className="material-symbols-outlined text-[#0df26c] text-5xl mb-3">school</span>
          <h2 className="text-2xl font-black mb-2">50% Student Discount</h2>
          <p className="text-sm text-slate-500">Verify your student status to unlock special pricing of ₹249/month</p>
        </div>

        {!submitted ? (
          <form onSubmit={handleVerify} className="space-y-4">
            <div><p className="text-sm font-semibold pb-2">University / College</p><input className="w-full rounded-xl border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base focus:ring-2 focus:ring-[#0df26c]/50 focus:outline-0 transition-all" placeholder="e.g., IIT Delhi" value={university} onChange={e=>setUniversity(e.target.value)} required /></div>
            <div><p className="text-sm font-semibold pb-2">Student Email (.edu / .ac.in)</p><input className="w-full rounded-xl border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base focus:ring-2 focus:ring-[#0df26c]/50 focus:outline-0 transition-all" placeholder="john@university.ac.in" type="email" value={studentEmail} onChange={e=>setStudentEmail(e.target.value)} required /></div>
            <button type="submit" className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98]">Verify Student Status</button>
          </form>
        ) : (
          <div className="text-center space-y-4">
            <div className="bg-[#0df26c]/10 rounded-2xl p-6 border border-[#0df26c]/20">
              <span className="material-symbols-outlined text-[#0df26c] text-5xl mb-3" style={{fontVariationSettings:"'FILL' 1"}}>mark_email_read</span>
              <h3 className="font-bold text-lg mb-2">Verification Email Sent</h3>
              <p className="text-sm text-slate-500">Check <strong>{studentEmail}</strong> for a verification link.</p>
            </div>
            <button onClick={() => navigate('/pro')} className="bg-[#0df26c] text-[#1a2e23] font-bold py-3 px-8 rounded-xl">Continue to Pro Plans</button>
          </div>
        )}
      </div>
    </div>
  );
};

export default StudentVerification;
