import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { subscriptionService } from '../services/api';

const ProSubscription = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [selectedPlan, setSelectedPlan] = useState('monthly');
  const [loading, setLoading] = useState(false);
  const [subStatus, setSubStatus] = useState(null);
  const [error, setError] = useState('');
  const [cancelLoading, setCancelLoading] = useState(false);

  useEffect(() => {
    if (!user) { navigate('/login'); return; }
    const fetchStatus = async () => {
      try {
        const data = await subscriptionService.getStatus();
        setSubStatus(data);
      } catch {}
    };
    fetchStatus();
  }, [user, navigate]);

  const handleSubscribe = async () => {
    setError('');
    setLoading(true);
    try {
      const data = await subscriptionService.createRazorpaySubscription(selectedPlan);
      // If Razorpay checkout is available, open it
      if (window.Razorpay && data.razorpay_subscription_id) {
        const options = {
          key: import.meta.env.VITE_RAZORPAY_KEY_ID || '',
          subscription_id: data.razorpay_subscription_id,
          name: 'NutriSnap Pro',
          description: `${selectedPlan === 'monthly' ? 'Monthly' : 'Yearly'} Premium Plan`,
          handler: () => {
            navigate('/dashboard');
          },
          theme: { color: '#0df26c' },
        };
        const rzp = new window.Razorpay(options);
        rzp.open();
      } else if (data.short_url) {
        window.open(data.short_url, '_blank');
      } else {
        navigate('/dashboard');
      }
    } catch (err) {
      const msg = err?.response?.data?.error?.message || 'Failed to create subscription.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    setCancelLoading(true);
    try {
      await subscriptionService.cancel(true);
      const data = await subscriptionService.getStatus();
      setSubStatus(data);
    } catch (err) {
      setError(err?.response?.data?.error?.message || 'Failed to cancel.');
    } finally {
      setCancelLoading(false);
    }
  };

  const plans = [
    { id: 'monthly', name: 'Monthly', price: '₹499', period: '/month', features: ['AI Diet Coach', 'Unlimited Meal Plans', 'Priority Support'] },
    { id: 'yearly', name: 'Yearly', price: '₹3,999', period: '/year', badge: 'SAVE 33%', features: ['Everything in Monthly', '12 Months for price of 8', 'Exclusive Recipes'] },
  ];

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen pb-10">
      {/* Header */}
      <div className="relative bg-slate-900 text-white pt-6 pb-16 px-6 overflow-hidden">
        <div className="absolute -right-16 -top-16 size-64 bg-[#0df26c]/10 rounded-full blur-3xl"></div>
        <div className="absolute -left-16 -bottom-16 size-48 bg-[#0df26c]/5 rounded-full blur-3xl"></div>
        <div className="relative z-10">
          <Link to="/dashboard" className="inline-flex items-center text-slate-400 hover:text-white mb-6">
            <span className="material-symbols-outlined mr-1">arrow_back</span>
            <span className="text-sm font-medium">Back</span>
          </Link>
          <div className="flex items-center gap-2 mb-2">
            <span className="material-symbols-outlined text-[#0df26c]">workspace_premium</span>
            <span className="text-xs font-bold uppercase tracking-widest text-[#0df26c]">Go Pro</span>
          </div>
          <h1 className="text-3xl font-black mb-2">Unlock Your Full Potential</h1>
          <p className="text-slate-400 text-sm leading-relaxed">Supercharge your diet with AI coaching, unlimited meal plans, and premium nutrition insights.</p>
        </div>
      </div>

      <div className="px-6 -mt-10 relative z-10 space-y-6">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-xl">{error}</div>
        )}

        {/* If already premium, show status */}
        {subStatus?.is_premium ? (
          <div className="bg-white rounded-2xl p-6 shadow-lg border border-[#0df26c]/20 space-y-4">
            <div className="flex items-center gap-3">
              <span className="material-symbols-outlined text-[#0df26c] text-3xl" style={{fontVariationSettings:"'FILL' 1"}}>verified</span>
              <div>
                <h3 className="text-xl font-bold text-[#065f46]">You're a Pro Member!</h3>
                <p className="text-sm text-slate-500">All premium features are unlocked.</p>
              </div>
            </div>
            {subStatus.subscription && (
              <div className="bg-[#0df26c]/5 rounded-xl p-4 space-y-2 text-sm">
                <div className="flex justify-between"><span className="text-slate-500">Plan</span><span className="font-bold capitalize">{subStatus.subscription.plan_type || 'Premium'}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Status</span><span className="font-bold text-[#0df26c] capitalize">{subStatus.subscription.status}</span></div>
                {subStatus.subscription.valid_until && (
                  <div className="flex justify-between"><span className="text-slate-500">Valid Until</span><span className="font-bold">{new Date(subStatus.subscription.valid_until).toLocaleDateString()}</span></div>
                )}
              </div>
            )}
            <button
              onClick={handleCancel}
              disabled={cancelLoading}
              className="w-full py-3 rounded-xl border-2 border-red-200 text-red-600 font-bold hover:bg-red-50 transition-colors disabled:opacity-50"
            >
              {cancelLoading ? 'Cancelling...' : 'Cancel Subscription'}
            </button>
          </div>
        ) : (
          <>
            {/* Plan Selection */}
            <div className="grid grid-cols-2 gap-4">
              {plans.map(plan => (
                <button
                  key={plan.id}
                  onClick={() => setSelectedPlan(plan.id)}
                  className={`relative bg-white rounded-2xl p-5 text-left shadow-sm border-2 transition-all duration-200 ${
                    selectedPlan === plan.id
                      ? 'border-[#0df26c] shadow-lg shadow-[#0df26c]/10'
                      : 'border-transparent hover:border-slate-200'
                  }`}
                >
                  {plan.badge && (
                    <span className="absolute -top-2 right-3 bg-[#0df26c] text-[#1a2e23] text-[10px] font-bold px-2 py-0.5 rounded-full">{plan.badge}</span>
                  )}
                  <p className="text-sm font-bold text-slate-500 mb-1">{plan.name}</p>
                  <p className="text-2xl font-black">{plan.price}<span className="text-xs font-normal text-slate-400">{plan.period}</span></p>
                  {selectedPlan === plan.id && (
                    <span className="material-symbols-outlined text-[#0df26c] absolute top-3 right-3" style={{fontVariationSettings:"'FILL' 1"}}>check_circle</span>
                  )}
                </button>
              ))}
            </div>

            {/* Features */}
            <div className="bg-white rounded-2xl p-6 shadow-sm space-y-4">
              <h3 className="font-bold text-lg">What's Included</h3>
              {[
                {icon:'auto_awesome', title:'AI Diet Coach', desc:'Personalized meal suggestions powered by AI'},
                {icon:'restaurant_menu', title:'Unlimited Meal Plans', desc:'Access hundreds of curated recipes'},
                {icon:'analytics', title:'Advanced Analytics', desc:'Deep nutrition insights and trend tracking'},
                {icon:'support_agent', title:'Priority Support', desc:'Get help from nutrition experts 24/7'},
              ].map((f, i) => (
                <div key={i} className="flex items-start gap-3">
                  <div className="size-10 bg-[#0df26c]/10 rounded-lg flex items-center justify-center shrink-0">
                    <span className="material-symbols-outlined text-[#065f46]">{f.icon}</span>
                  </div>
                  <div>
                    <p className="font-bold text-sm">{f.title}</p>
                    <p className="text-xs text-slate-500">{f.desc}</p>
                  </div>
                </div>
              ))}
            </div>

            {/* Subscribe Button */}
            <button
              onClick={handleSubscribe}
              disabled={loading}
              className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all duration-300 active:scale-[0.98] disabled:opacity-60 text-lg"
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none"/><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"/></svg>
                  Processing...
                </span>
              ) : `Subscribe ${selectedPlan === 'monthly' ? '₹499/mo' : '₹3,999/yr'}`}
            </button>

            <p className="text-center text-xs text-slate-400">Cancel anytime. No hidden fees.</p>
          </>
        )}
      </div>
    </div>
  );
};

export default ProSubscription;
