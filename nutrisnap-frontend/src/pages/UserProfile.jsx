import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { subscriptionService } from '../services/api';

const UserProfile = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [subStatus, setSubStatus] = useState(null);

  useEffect(() => {
    if (!user) { navigate('/login'); return; }
    subscriptionService.getStatus().then(setSubStatus).catch(() => {});
  }, [user, navigate]);

  const handleLogout = () => { logout(); navigate('/login'); };

  const savedRecipes = [
    { name: 'Grilled Salmon Bowl', cal: '520 kcal', tag: 'High Protein' },
    { name: 'Avocado Smoothie', cal: '280 kcal', tag: 'Quick Meal' },
    { name: 'Quinoa Salad', cal: '420 kcal', tag: 'Meal Prep' },
  ];

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen pb-24">
      {/* Header */}
      <div className="bg-gradient-to-b from-slate-900 to-[#1a2e23] text-white pt-6 pb-12 px-6 relative overflow-hidden">
        <div className="absolute -right-16 -top-16 size-64 bg-[#0df26c]/10 rounded-full blur-3xl"></div>
        <div className="flex items-center justify-between mb-8">
          <Link to="/dashboard"><span className="material-symbols-outlined text-slate-400">arrow_back</span></Link>
          <h1 className="text-lg font-bold">Profile</h1>
          <button><span className="material-symbols-outlined text-slate-400">settings</span></button>
        </div>
        <div className="flex flex-col items-center">
          <div className="size-20 rounded-full bg-[#0df26c]/20 border-2 border-[#0df26c] flex items-center justify-center mb-3">
            <span className="material-symbols-outlined text-[#0df26c] text-4xl">person</span>
          </div>
          <h2 className="text-xl font-bold">{user?.full_name || 'User'}</h2>
          <p className="text-sm text-slate-400">{user?.email}</p>
          {subStatus?.is_premium && (
            <span className="mt-2 px-3 py-1 bg-[#0df26c]/20 rounded-full text-xs font-bold text-[#0df26c]">✦ PRO MEMBER</span>
          )}
        </div>
      </div>

      <div className="px-6 -mt-6 space-y-4">
        {/* Stats */}
        <div className="bg-white rounded-2xl p-5 shadow-sm grid grid-cols-3 gap-4 border border-slate-100">
          {[{label:'Streak',value:'14',unit:'days'},{label:'Logged',value:'342',unit:'meals'},{label:'Goal',value:'78',unit:'%'}].map(s=>(
            <div key={s.label} className="flex flex-col items-center">
              <p className="text-2xl font-black">{s.value}</p>
              <p className="text-[10px] text-slate-500 uppercase font-bold">{s.unit}</p>
              <p className="text-xs text-slate-400 mt-1">{s.label}</p>
            </div>
          ))}
        </div>

        {/* Saved Recipes */}
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-bold">Saved Recipes</h3>
            <span className="text-xs text-[#0df26c] font-bold">View All</span>
          </div>
          <div className="space-y-3">
            {savedRecipes.map((r, i) => (
              <div key={i} className="flex items-center gap-3 p-3 rounded-xl bg-[#f5f8f7] border border-slate-100">
                <div className="size-12 rounded-lg bg-[#0df26c]/10 flex items-center justify-center">
                  <span className="material-symbols-outlined text-[#065f46]">restaurant</span>
                </div>
                <div className="flex-1">
                  <p className="font-bold text-sm">{r.name}</p>
                  <p className="text-xs text-slate-500">{r.cal}</p>
                </div>
                <span className="text-[10px] font-bold bg-[#0df26c]/10 text-[#065f46] px-2 py-1 rounded-full">{r.tag}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Menu Options */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
          {[
            {icon:'workspace_premium',label:'Manage Subscription',to:'/pro'},
            {icon:'analytics',label:'Nutrition Insights',to:'/dashboard'},
            {icon:'help',label:'Help & Support',to:'#'},
          ].map((item,i)=>(
            <Link key={i} to={item.to} className="flex items-center gap-3 p-4 border-b border-slate-50 last:border-0 hover:bg-slate-50 transition-colors">
              <span className="material-symbols-outlined text-[#065f46]">{item.icon}</span>
              <span className="flex-1 font-medium text-sm">{item.label}</span>
              <span className="material-symbols-outlined text-slate-400 text-lg">chevron_right</span>
            </Link>
          ))}
        </div>

        {/* Logout */}
        <button onClick={handleLogout} className="w-full py-3 rounded-xl border-2 border-red-200 text-red-600 font-bold hover:bg-red-50 transition-colors">
          Sign Out
        </button>
      </div>

      {/* Bottom Nav */}
      <div className="fixed bottom-0 left-0 right-0 bg-white/90 backdrop-blur-xl border-t border-slate-100 px-6 pb-6 pt-3 flex items-center justify-between z-50">
        <Link to="/dashboard" className="flex flex-col items-center gap-1 text-slate-400"><span className="material-symbols-outlined">home</span><span className="text-[10px] font-bold">HOME</span></Link>
        <Link to="/meal-plan" className="flex flex-col items-center gap-1 text-slate-400"><span className="material-symbols-outlined">calendar_today</span><span className="text-[10px] font-bold">PLAN</span></Link>
        <div className="relative -top-6"><Link to="/scanner" className="size-14 bg-[#0df26c] text-slate-900 rounded-full flex items-center justify-center shadow-lg shadow-[#0df26c]/40"><span className="material-symbols-outlined text-3xl">add</span></Link></div>
        <Link to="/pro" className="flex flex-col items-center gap-1 text-slate-400"><span className="material-symbols-outlined">workspace_premium</span><span className="text-[10px] font-bold">PRO</span></Link>
        <Link to="/profile" className="flex flex-col items-center gap-1 text-[#0df26c]"><span className="material-symbols-outlined" style={{fontVariationSettings:"'FILL' 1"}}>person</span><span className="text-[10px] font-bold">PROFILE</span></Link>
      </div>
    </div>
  );
};

export default UserProfile;
