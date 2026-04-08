import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const LoginScreen = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuth();

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(email, password);
      navigate('/dashboard');
    } catch (err) {
      const detail = err?.response?.data?.detail;
      let msg;
      if (Array.isArray(detail)) {
        msg = detail.map(d => d.msg || d.message).join('. ');
      } else if (typeof detail === 'string') {
        msg = detail;
      } else {
        msg = err?.response?.data?.error?.message || err?.response?.data?.message || 'Invalid credentials. Please try again.';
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
        <div className="text-[#1a2e23] flex size-12 shrink-0 items-center cursor-pointer">
          <span className="material-symbols-outlined">arrow_back</span>
        </div>
        <h2 className="text-[#1a2e23] text-lg font-bold leading-tight tracking-tight flex-1 text-center pr-12">Premium Diet Planner</h2>
      </div>

      {/* Logo & Title */}
      <div className="flex flex-col items-center px-6 pt-8 pb-4">
        <div className="w-20 h-20 bg-[#0df26c]/20 rounded-xl flex items-center justify-center mb-6">
          <span className="material-symbols-outlined text-[#065f46] text-5xl">nutrition</span>
        </div>
        <h1 className="text-[#1a2e23] tracking-tight text-3xl font-bold leading-tight text-center">Welcome Back</h1>
        <p className="text-slate-600 mt-2 text-center">Continue your journey to a healthier you.</p>
      </div>

      {/* Form */}
      <form onSubmit={handleLogin} className="max-w-[480px] w-full mx-auto px-6 space-y-4">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl animate-pulse">
            {error}
          </div>
        )}

        {/* Email Input */}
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

        {/* Password Input */}
        <div className="flex flex-col w-full">
          <div className="flex justify-between items-end pb-2">
            <p className="text-[#1a2e23] text-sm font-semibold leading-normal">Password</p>
            <Link to="/forgot-password" className="text-[#065f46] text-xs font-semibold hover:underline">Forgot Password?</Link>
          </div>
          <div className="flex w-full items-stretch rounded-xl overflow-hidden border border-[#065f46]/10 bg-white focus-within:ring-2 focus-within:ring-[#0df26c]/50 transition-all">
            <input
              className="flex w-full text-[#1a2e23] focus:outline-0 bg-white h-14 placeholder:text-slate-400 p-[15px] text-base font-normal border-none"
              placeholder="••••••••"
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
            <div
              className="text-slate-400 flex items-center justify-center px-4 cursor-pointer hover:text-slate-600 transition-colors"
              onClick={() => setShowPassword(!showPassword)}
            >
              <span className="material-symbols-outlined">{showPassword ? 'visibility_off' : 'visibility'}</span>
            </div>
          </div>
        </div>

        {/* Login Button */}
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all duration-300 active:scale-[0.98] mt-4 disabled:opacity-60 disabled:cursor-not-allowed"
        >
          {loading ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
              Logging in...
            </span>
          ) : 'Login to My Plan'}
        </button>

        {/* Divider */}
        <div className="relative flex py-5 items-center">
          <div className="flex-grow border-t border-[#065f46]/10"></div>
          <span className="flex-shrink mx-4 text-slate-400 text-sm font-medium">OR</span>
          <div className="flex-grow border-t border-[#065f46]/10"></div>
        </div>

        {/* Social Logins */}
        <div className="grid grid-cols-2 gap-4">
          {['Google', 'Apple', 'Facebook', 'LinkedIn'].map((provider) => (
            <button
              key={provider}
              type="button"
              className="flex items-center justify-center gap-3 border border-[#065f46]/10 bg-white py-3 rounded-xl hover:bg-slate-50 transition-colors shadow-sm hover:shadow-md active:bg-slate-100"
            >
              <span className="text-sm font-semibold">{provider}</span>
            </button>
          ))}
        </div>
      </form>

      {/* Bottom Link */}
      <div className="mt-auto pb-10 px-6 text-center">
        <p className="text-slate-600 text-sm">
          Don't have an account?{' '}
          <Link to="/signup" className="text-[#065f46] font-bold hover:underline">Sign Up</Link>
        </p>
      </div>
    </div>
  );
};

export default LoginScreen;
