import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { authService } from '../services/api';

const SignupScreen = () => {
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSignup = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await authService.signup({ full_name: fullName, email, password });
      // Backend AuthResponse wraps tokens inside `tokens` object
      const tokens = data.tokens || data;
      if (tokens.access_token) localStorage.setItem('access_token', tokens.access_token);
      if (tokens.refresh_token) localStorage.setItem('refresh_token', tokens.refresh_token);
      navigate('/dashboard');
    } catch (err) {
      // Handle Pydantic validation errors (422) with detail array
      const detail = err?.response?.data?.detail;
      let msg;
      if (Array.isArray(detail)) {
        msg = detail.map(d => d.msg || d.message).join('. ');
      } else if (typeof detail === 'string') {
        msg = detail;
      } else {
        msg = err?.response?.data?.error?.message || err?.response?.data?.message || 'Signup failed. Please try again.';
      }
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative flex h-full min-h-screen w-full flex-col bg-[#f5f8f7] overflow-x-hidden font-[Inter]">
      {/* Header */}
      <div className="flex items-center p-4 justify-between">
        <Link to="/login" className="text-[#1a2e23] flex size-12 shrink-0 items-center cursor-pointer">
          <span className="material-symbols-outlined">arrow_back</span>
        </Link>
        <h2 className="text-[#1a2e23] text-lg font-bold leading-tight tracking-tight flex-1 text-center pr-12">Premium Diet Planner</h2>
      </div>

      {/* Logo */}
      <div className="flex flex-col items-center px-6 pt-8 pb-4">
        <div className="w-20 h-20 bg-[#0df26c]/20 rounded-xl flex items-center justify-center mb-6">
          <span className="material-symbols-outlined text-[#065f46] text-5xl">nutrition</span>
        </div>
        <h1 className="text-[#1a2e23] tracking-tight text-3xl font-bold leading-tight text-center">Create Account</h1>
        <p className="text-slate-600 mt-2 text-center">Start your journey to better nutrition.</p>
      </div>

      {/* Form */}
      <form onSubmit={handleSignup} className="max-w-[480px] w-full mx-auto px-6 space-y-4">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl">
            {error}
          </div>
        )}

        <div className="flex flex-col w-full">
          <p className="text-[#1a2e23] text-sm font-semibold leading-normal pb-2">Full Name</p>
          <input
            className="flex w-full rounded-xl text-[#1a2e23] focus:outline-0 focus:ring-2 focus:ring-[#0df26c]/50 border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base font-normal transition-all"
            placeholder="John Doe"
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
          />
        </div>

        <div className="flex flex-col w-full">
          <p className="text-[#1a2e23] text-sm font-semibold leading-normal pb-2">Email Address</p>
          <input
            className="flex w-full rounded-xl text-[#1a2e23] focus:outline-0 focus:ring-2 focus:ring-[#0df26c]/50 border border-[#065f46]/10 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base font-normal transition-all"
            placeholder="name@example.com"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>

        <div className="flex flex-col w-full">
          <p className="text-[#1a2e23] text-sm font-semibold leading-normal pb-2">Password</p>
          <div className="flex w-full items-stretch rounded-xl overflow-hidden border border-[#065f46]/10 bg-white focus-within:ring-2 focus-within:ring-[#0df26c]/50 transition-all">
            <input
              className="flex w-full text-[#1a2e23] focus:outline-0 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base font-normal border-none"
              placeholder="Min 8 chars, uppercase, digit, special"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <div className="text-slate-400 flex items-center justify-center px-4 cursor-pointer hover:text-slate-600" onClick={() => setShowPassword(!showPassword)}>
              <span className="material-symbols-outlined">{showPassword ? 'visibility_off' : 'visibility'}</span>
            </div>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all duration-300 active:scale-[0.98] mt-4 disabled:opacity-60"
        >
          {loading ? 'Creating Account...' : 'Create My Plan'}
        </button>
      </form>

      <div className="mt-auto pb-10 px-6 text-center">
        <p className="text-slate-600 text-sm">
          Already have an account?{' '}
          <Link to="/login" className="text-[#065f46] font-bold hover:underline">Log In</Link>
        </p>
      </div>
    </div>
  );
};

export default SignupScreen;
