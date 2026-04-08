import React, { useState, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';

const VerificationCode = () => {
  const [code, setCode] = useState(['', '', '', '', '', '']);
  const inputsRef = useRef([]);
  const navigate = useNavigate();

  const handleChange = (index, value) => {
    if (!/^\d?$/.test(value)) return;
    const newCode = [...code];
    newCode[index] = value;
    setCode(newCode);
    if (value && index < 5) inputsRef.current[index + 1]?.focus();
    if (newCode.every(d => d !== '')) {
      setTimeout(() => navigate('/verify-success'), 500);
    }
  };

  const handleKeyDown = (index, e) => {
    if (e.key === 'Backspace' && !code[index] && index > 0) inputsRef.current[index - 1]?.focus();
  };

  return (
    <div className="relative flex h-full min-h-screen w-full flex-col bg-[#f5f8f7] font-[Inter]">
      <div className="flex items-center p-4 justify-between">
        <Link to="/forgot-password" className="text-[#1a2e23] flex size-12 shrink-0 items-center"><span className="material-symbols-outlined">arrow_back</span></Link>
        <h2 className="text-[#1a2e23] text-lg font-bold flex-1 text-center pr-12">Verification</h2>
      </div>

      <div className="flex flex-col items-center px-6 pt-8 pb-4">
        <div className="w-20 h-20 bg-[#0df26c]/20 rounded-xl flex items-center justify-center mb-6">
          <span className="material-symbols-outlined text-[#065f46] text-5xl">verified_user</span>
        </div>
        <h1 className="text-[#1a2e23] text-3xl font-bold text-center">Enter Code</h1>
        <p className="text-slate-600 mt-2 text-center">We sent a 6-digit code to your email</p>
      </div>

      <div className="max-w-[480px] w-full mx-auto px-6">
        <div className="flex justify-center gap-3 mb-8">
          {code.map((digit, i) => (
            <input key={i} ref={el => inputsRef.current[i] = el} type="text" inputMode="numeric" maxLength={1} value={digit}
              onChange={e => handleChange(i, e.target.value)} onKeyDown={e => handleKeyDown(i, e)}
              className="w-12 h-14 text-center text-2xl font-bold rounded-xl border-2 border-[#065f46]/10 bg-white focus:outline-none focus:border-[#0df26c] focus:ring-2 focus:ring-[#0df26c]/30 transition-all"
            />
          ))}
        </div>
        <button onClick={() => navigate('/verify-success')} className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98]">
          Verify Code
        </button>
        <p className="text-center text-sm text-slate-500 mt-4">
          Didn't receive the code? <button className="text-[#065f46] font-bold hover:underline">Resend</button>
        </p>
      </div>
    </div>
  );
};

export default VerificationCode;
