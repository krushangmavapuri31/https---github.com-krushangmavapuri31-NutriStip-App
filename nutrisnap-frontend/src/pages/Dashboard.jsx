import React, { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { subscriptionService } from '../services/api';

const Dashboard = () => {
  const { user, logout, loading: authLoading } = useAuth();
  const navigate = useNavigate();
  const [subStatus, setSubStatus] = useState(null);

  useEffect(() => {
    if (!authLoading && !user) {
      navigate('/login');
    }
  }, [user, authLoading, navigate]);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const data = await subscriptionService.getStatus();
        setSubStatus(data);
      } catch { /* ignore if no subscription */ }
    };
    if (user) fetchStatus();
  }, [user]);

  if (authLoading) {
    return (
      <div className="min-h-screen bg-[#f5f8f7] flex items-center justify-center">
        <div className="animate-spin h-8 w-8 border-4 border-[#0df26c] border-t-transparent rounded-full"></div>
      </div>
    );
  }

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen pb-24">
      {/* Top Navigation */}
      <nav className="flex items-center justify-between px-6 py-4 sticky top-0 z-50 bg-[#f5f8f7]/80 backdrop-blur-md">
        <div className="flex items-center gap-3">
          <div className="size-10 rounded-full border-2 border-[#0df26c] p-0.5">
            <div className="size-full rounded-full bg-[#0df26c]/20 flex items-center justify-center">
              <span className="material-symbols-outlined text-[#065f46]">person</span>
            </div>
          </div>
          <div>
            <p className="text-xs text-slate-500 font-medium">Good Morning,</p>
            <p className="text-sm font-bold">{user?.full_name || user?.email || 'User'}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button className="size-10 flex items-center justify-center rounded-full bg-[#0df26c]/10 text-slate-900 hover:bg-[#0df26c]/20 transition-colors">
            <span className="material-symbols-outlined">notifications</span>
          </button>
          <button onClick={handleLogout} className="size-10 flex items-center justify-center rounded-full bg-red-50 text-red-600 hover:bg-red-100 transition-colors" title="Logout">
            <span className="material-symbols-outlined">logout</span>
          </button>
        </div>
      </nav>

      <main className="px-6 space-y-6">
        {/* Premium Banner */}
        {subStatus && !subStatus.is_premium && (
          <Link to="/pro" className="block bg-gradient-to-r from-slate-900 to-[#1a2e23] text-white rounded-xl p-5 relative overflow-hidden group">
            <div className="relative z-10 flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="material-symbols-outlined text-[#0df26c] text-sm">workspace_premium</span>
                  <span className="text-xs font-bold uppercase tracking-widest text-[#0df26c]">Unlock Pro</span>
                </div>
                <p className="text-sm text-slate-300">Get AI-powered diet coaching & meal plans</p>
              </div>
              <span className="material-symbols-outlined text-[#0df26c] group-hover:translate-x-1 transition-transform">arrow_forward</span>
            </div>
            <div className="absolute -right-8 -top-8 size-32 bg-[#0df26c]/10 rounded-full blur-3xl"></div>
          </Link>
        )}

        {/* Active Premium Badge */}
        {subStatus?.is_premium && (
          <div className="bg-gradient-to-r from-[#0df26c]/20 to-[#065f46]/10 rounded-xl p-4 flex items-center gap-3 border border-[#0df26c]/20">
            <span className="material-symbols-outlined text-[#065f46]" style={{fontVariationSettings: "'FILL' 1"}}>verified</span>
            <div>
              <p className="text-sm font-bold text-[#065f46]">Premium Active</p>
              <p className="text-xs text-slate-500">All features unlocked</p>
            </div>
          </div>
        )}

        {/* Daily Fuel Progress */}
        <section className="flex flex-col items-center py-6 bg-white rounded-xl shadow-sm border border-[#0df26c]/10">
          <h2 className="text-lg font-bold mb-6">Daily Fuel</h2>
          <div className="relative size-64 flex items-center justify-center">
            <svg className="size-full -rotate-90">
              <circle className="text-[#0df26c]/10" cx="128" cy="128" fill="transparent" r="110" stroke="currentColor" strokeWidth="12"></circle>
              <circle className="text-[#0df26c]" cx="128" cy="128" fill="transparent" r="110" stroke="currentColor" strokeDasharray="691" strokeDashoffset="172" strokeLinecap="round" strokeWidth="12"></circle>
            </svg>
            <div className="absolute flex flex-col items-center">
              <span className="text-4xl font-black">1,850</span>
              <span className="text-slate-500 text-sm font-medium">/ 2,400 kcal</span>
              <div className="mt-2 px-3 py-1 bg-[#0df26c]/20 rounded-full text-xs font-bold text-slate-800">75% GOAL</div>
            </div>
          </div>
          <div className="flex gap-4 mt-8 w-full px-6">
            {[{label:'PROTEIN',value:'120g'},{label:'CARBS',value:'210g'},{label:'FATS',value:'45g'}].map(m=>(
              <div key={m.label} className="flex-1 flex flex-col items-center p-3 bg-[#0df26c]/5 rounded-lg border border-[#0df26c]/10">
                <span className="text-xs font-semibold text-slate-500">{m.label}</span>
                <span className="text-lg font-bold">{m.value}</span>
              </div>
            ))}
          </div>
        </section>

        {/* AI Recommendation Card */}
        <section className="bg-slate-900 text-white rounded-xl p-6 relative overflow-hidden">
          <div className="relative z-10">
            <div className="flex items-center gap-2 mb-4">
              <span className="material-symbols-outlined text-[#0df26c]">auto_awesome</span>
              <span className="text-xs font-bold uppercase tracking-widest text-[#0df26c]">AI Rec of the Hour</span>
            </div>
            <h3 className="text-xl font-bold mb-2">High-Octane Snack Needed</h3>
            <p className="text-slate-400 text-sm mb-4 leading-relaxed">Your glucose levels are dipping. Have 15g of almonds and a small green apple to maintain metabolic flow.</p>
            <button className="bg-[#0df26c] text-slate-900 px-6 py-2.5 rounded-lg font-bold text-sm hover:opacity-90 transition-opacity">
              Log Recommendation
            </button>
          </div>
          <div className="absolute -right-12 -top-12 size-48 bg-[#0df26c]/20 rounded-full blur-3xl"></div>
        </section>

        {/* Hydration & Bio-Rhythm */}
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-white rounded-xl p-5 border border-[#0df26c]/10 relative overflow-hidden flex flex-col h-48">
            <div className="relative z-10 flex flex-col h-full">
              <span className="material-symbols-outlined text-blue-500 mb-2">water_drop</span>
              <h4 className="font-bold">Hydration</h4>
              <p className="text-2xl font-black mt-auto">1.2<span className="text-sm font-normal text-slate-500">/2.5L</span></p>
              <button className="mt-2 size-8 bg-blue-500 text-white rounded-full flex items-center justify-center self-end shadow-lg shadow-blue-500/30">
                <span className="material-symbols-outlined text-sm">add</span>
              </button>
            </div>
            <div className="absolute bottom-0 left-0 w-full h-1/2 bg-blue-500/10">
              <div className="absolute top-0 left-0 w-full h-4 bg-blue-500/10 rounded-t-full"></div>
            </div>
          </div>
          <div className="bg-white rounded-xl p-5 border border-[#0df26c]/10 flex flex-col h-48">
            <span className="material-symbols-outlined text-[#0df26c] mb-2">electric_bolt</span>
            <h4 className="font-bold">Bio-Rhythm</h4>
            <div className="mt-auto space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-slate-500">Sync Status</span>
                <span className="font-bold text-[#0df26c]">92%</span>
              </div>
              <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                <div className="bg-[#0df26c] h-full rounded-full" style={{width:'92%'}}></div>
              </div>
              <p className="text-[10px] text-slate-400 leading-tight">Peak performance window: 10:00 AM - 1:00 PM</p>
            </div>
          </div>
        </div>

        {/* Meal Timeline */}
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-bold">Meal Timeline</h3>
            <button className="text-[#0df26c] text-sm font-bold">View All</button>
          </div>
          <div className="space-y-3">
            {[
              {name:'Avocado Toast & Egg', time:'Breakfast • 8:30 AM', cal:'420 kcal'},
              {name:'Quinoa Protein Bowl',  time:'Lunch • 1:15 PM',     cal:'650 kcal'},
            ].map((meal, i) => (
              <div key={i} className="flex items-center gap-4 bg-white p-4 rounded-xl border border-[#0df26c]/5">
                <div className="size-12 rounded-lg bg-[#0df26c]/10 flex items-center justify-center">
                  <span className="material-symbols-outlined text-[#065f46]">restaurant</span>
                </div>
                <div className="flex-1">
                  <p className="font-bold text-sm">{meal.name}</p>
                  <p className="text-xs text-slate-500">{meal.time}</p>
                </div>
                <p className="font-bold text-sm text-slate-700">{meal.cal}</p>
              </div>
            ))}
          </div>
        </section>
      </main>

      {/* Bottom Navigation Bar */}
      <div className="fixed bottom-0 left-0 right-0 bg-white/90 backdrop-blur-xl border-t border-slate-100 px-6 pb-6 pt-3 flex items-center justify-between z-50">
        <Link to="/dashboard" className="flex flex-col items-center gap-1 text-[#0df26c]">
          <span className="material-symbols-outlined" style={{fontVariationSettings:"'FILL' 1"}}>home</span>
          <span className="text-[10px] font-bold">HOME</span>
        </Link>
        <Link to="/meal-plan" className="flex flex-col items-center gap-1 text-slate-400">
          <span className="material-symbols-outlined">calendar_today</span>
          <span className="text-[10px] font-bold">PLAN</span>
        </Link>
        <div className="relative -top-6">
          <button className="size-14 bg-[#0df26c] text-slate-900 rounded-full flex items-center justify-center shadow-lg shadow-[#0df26c]/40">
            <span className="material-symbols-outlined text-3xl">add</span>
          </button>
        </div>
        <Link to="/pro" className="flex flex-col items-center gap-1 text-slate-400">
          <span className="material-symbols-outlined">workspace_premium</span>
          <span className="text-[10px] font-bold">PRO</span>
        </Link>
        <Link to="/profile" className="flex flex-col items-center gap-1 text-slate-400">
          <span className="material-symbols-outlined">person</span>
          <span className="text-[10px] font-bold">PROFILE</span>
        </Link>
      </div>
    </div>
  );
};

export default Dashboard;
