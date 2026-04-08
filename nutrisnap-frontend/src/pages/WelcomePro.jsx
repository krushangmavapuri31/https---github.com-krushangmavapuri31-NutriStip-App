import React from 'react';
import { Link, useNavigate } from 'react-router-dom';

const WelcomePro = () => {
  const navigate = useNavigate();
  const features = [
    { icon: 'auto_awesome', title: 'AI Diet Coach', desc: 'Get personalized recommendations powered by AI' },
    { icon: 'restaurant_menu', title: 'Unlimited Recipes', desc: 'Access our complete library of curated recipes' },
    { icon: 'analytics', title: 'Advanced Analytics', desc: 'Deep dive into your nutrition trends' },
    { icon: 'speed', title: 'Priority Access', desc: 'Be the first to try new features' },
  ];

  return (
    <div className="bg-slate-900 font-[Inter] text-white min-h-screen flex flex-col relative overflow-hidden">
      <div className="absolute -right-32 -top-32 size-96 bg-[#0df26c]/10 rounded-full blur-3xl"></div>
      <div className="absolute -left-32 bottom-0 size-64 bg-[#0df26c]/5 rounded-full blur-3xl"></div>

      <div className="flex-1 flex flex-col items-center justify-center px-6 relative z-10">
        <div className="w-24 h-24 bg-[#0df26c]/20 rounded-2xl flex items-center justify-center mb-6">
          <span className="material-symbols-outlined text-[#0df26c] text-6xl" style={{fontVariationSettings:"'FILL' 1"}}>workspace_premium</span>
        </div>
        <h1 className="text-4xl font-black mb-2 text-center">Welcome to Pro!</h1>
        <p className="text-slate-400 text-center mb-8">You've unlocked the full NutriSnap experience.</p>

        <div className="w-full max-w-sm space-y-3 mb-8">
          {features.map((f, i) => (
            <div key={i} className="flex items-center gap-3 bg-white/5 backdrop-blur-sm rounded-xl p-4 border border-white/10">
              <div className="size-10 bg-[#0df26c]/10 rounded-lg flex items-center justify-center shrink-0">
                <span className="material-symbols-outlined text-[#0df26c]">{f.icon}</span>
              </div>
              <div>
                <p className="font-bold text-sm">{f.title}</p>
                <p className="text-xs text-slate-400">{f.desc}</p>
              </div>
              <span className="material-symbols-outlined text-[#0df26c] ml-auto" style={{fontVariationSettings:"'FILL' 1"}}>check_circle</span>
            </div>
          ))}
        </div>

        <button onClick={() => navigate('/dashboard')} className="w-full max-w-sm bg-[#0df26c] hover:bg-[#0be664] text-slate-900 font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98] text-lg">
          Start Exploring
        </button>
      </div>
    </div>
  );
};

export default WelcomePro;
