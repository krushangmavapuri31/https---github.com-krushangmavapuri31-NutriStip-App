import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { subscriptionService } from '../services/api';

const Checkout = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const plan = { name: 'Monthly Pro', price: '₹499', period: '/month' };

  const handlePayment = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await subscriptionService.createRazorpaySubscription('monthly');
      if (window.Razorpay && data.razorpay_subscription_id) {
        const options = {
          key: import.meta.env.VITE_RAZORPAY_KEY_ID || '',
          subscription_id: data.razorpay_subscription_id,
          name: 'NutriSnap Pro',
          description: 'Monthly Premium Plan',
          handler: () => navigate('/welcome-pro'),
          theme: { color: '#0df26c' },
          prefill: { email: user?.email || '' },
        };
        new window.Razorpay(options).open();
      } else if (data.short_url) {
        window.open(data.short_url, '_blank');
      }
    } catch (err) {
      setError(err?.response?.data?.error?.message || 'Payment failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen">
      <header className="px-6 py-4 flex items-center gap-3">
        <Link to="/pro" className="flex items-center justify-center size-10 rounded-full bg-slate-200/50"><span className="material-symbols-outlined">arrow_back</span></Link>
        <h1 className="text-lg font-bold">Checkout</h1>
      </header>

      <div className="px-6 space-y-6">
        {error && <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl">{error}</div>}

        {/* Order Summary */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <h3 className="font-bold mb-4">Order Summary</h3>
          <div className="flex items-center justify-between pb-4 border-b border-slate-100">
            <div className="flex items-center gap-3">
              <div className="size-12 bg-[#0df26c]/10 rounded-xl flex items-center justify-center"><span className="material-symbols-outlined text-[#065f46]">workspace_premium</span></div>
              <div><p className="font-bold">{plan.name}</p><p className="text-xs text-slate-500">Auto-renews {plan.period}</p></div>
            </div>
            <p className="text-xl font-black">{plan.price}</p>
          </div>
          <div className="flex justify-between py-3 text-sm"><span className="text-slate-500">Subtotal</span><span className="font-bold">₹499.00</span></div>
          <div className="flex justify-between py-3 text-sm"><span className="text-slate-500">GST (18%)</span><span className="font-bold">₹89.82</span></div>
          <div className="flex justify-between py-3 text-sm border-t border-slate-100 mt-2"><span className="font-bold">Total</span><span className="text-xl font-black text-[#065f46]">₹588.82</span></div>
        </div>

        {/* Security Badge */}
        <div className="flex items-center gap-3 bg-[#0df26c]/5 rounded-xl p-4 border border-[#0df26c]/20">
          <span className="material-symbols-outlined text-[#065f46]">lock</span>
          <div>
            <p className="text-sm font-bold text-[#065f46]">Secured by Razorpay</p>
            <p className="text-xs text-slate-500">256-bit SSL encryption</p>
          </div>
        </div>

        {/* Payment Button */}
        <button onClick={handlePayment} disabled={loading}
          className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98] disabled:opacity-60 text-lg">
          {loading ? 'Processing...' : 'Pay ₹588.82'}
        </button>
        <p className="text-center text-xs text-slate-400 pb-8">Cancel anytime from your profile settings.</p>
      </div>
    </div>
  );
};

export default Checkout;
