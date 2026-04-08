import React, { useState } from 'react';
import { Link } from 'react-router-dom';

const AIMealScanner = () => {
  const [scanning, setScanning] = useState(true);
  const [scannedFood] = useState({
    name: 'Organic Avocado Toast',
    calories: 420,
    protein: 12,
    carbs: 45,
    fats: 22,
    insight: 'High in healthy monounsaturated fats and fiber. Great post-workout choice.',
  });

  return (
    <div className="relative flex h-screen w-full flex-col overflow-hidden bg-[#f5f8f7] font-[Inter] text-slate-900">
      {/* Header Overlay */}
      <div className="absolute top-0 left-0 right-0 z-20 flex items-center justify-between p-4 bg-gradient-to-b from-black/60 to-transparent">
        <Link to="/dashboard" className="flex size-10 items-center justify-center rounded-full bg-white/10 backdrop-blur-md text-white">
          <span className="material-symbols-outlined">arrow_back</span>
        </Link>
        <div className="flex flex-col items-center">
          <span className="text-xs font-bold uppercase tracking-widest text-[#0df26c]">AI Vision Active</span>
          <h1 className="text-lg font-bold text-white">Meal Scanner</h1>
        </div>
        <button className="flex size-10 items-center justify-center rounded-full bg-white/10 backdrop-blur-md text-white">
          <span className="material-symbols-outlined">history</span>
        </button>
      </div>

      {/* Camera Viewfinder Area */}
      <div className="relative flex-1 bg-slate-900 overflow-hidden">
        <img
          alt="Organic avocado toast on a ceramic plate"
          className="h-full w-full object-cover opacity-80"
          src="https://lh3.googleusercontent.com/aida-public/AB6AXuBLhvx0yojTq7LL4RNzA3mt1PqB2p8BA-9GZw9YQ5EZgvQGfjhUuYocq3vV93M32dxWMG2diiCGfoyvNb4XiNwm0WfUQGmR-dVYqTf6T9SeIzWGGeLja_KnvgW8Nk1DDLkF_aUmCgbD6b9BfxzFHDF0UkCOeRK-r6BQrIaxZvfhkASc1N3eHLA__k3AmCCnYSXGjrVcFFtBQpzy1ndZeHxpjXC1CuIZkhB7Kg7D7M7SE6xvDRy5JMGJ-it9MxJ_tJHWnkkjqj0noaI"
        />
        {/* Scanning Overlay */}
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="relative w-64 h-64">
            <div className="absolute top-0 left-0 w-10 h-10 border-t-4 border-l-4 border-[#0df26c] rounded-tl-lg"></div>
            <div className="absolute top-0 right-0 w-10 h-10 border-t-4 border-r-4 border-[#0df26c] rounded-tr-lg"></div>
            <div className="absolute bottom-0 left-0 w-10 h-10 border-b-4 border-l-4 border-[#0df26c] rounded-bl-lg"></div>
            <div className="absolute bottom-0 right-0 w-10 h-10 border-b-4 border-r-4 border-[#0df26c] rounded-br-lg"></div>
            {scanning && (
              <div className="absolute top-[20%] w-full h-[100px] bg-gradient-to-b from-transparent via-[#0df26c] to-transparent opacity-50 animate-pulse"></div>
            )}
            <div className="absolute -bottom-12 left-1/2 -translate-x-1/2 whitespace-nowrap bg-[#0df26c]/90 px-4 py-2 rounded-full shadow-lg">
              <p className="text-slate-900 text-sm font-bold flex items-center gap-2">
                <span className="material-symbols-outlined text-[18px]">motion_photos_on</span>
                Identifying: {scannedFood.name}...
              </p>
            </div>
          </div>
        </div>
        {/* Side Actions */}
        <div className="absolute right-4 top-1/2 -translate-y-1/2 flex flex-col gap-4">
          <button className="flex size-12 items-center justify-center rounded-xl bg-black/40 backdrop-blur-md text-white border border-white/20">
            <span className="material-symbols-outlined">flash_on</span>
          </button>
          <button className="flex size-12 items-center justify-center rounded-xl bg-black/40 backdrop-blur-md text-white border border-white/20">
            <span className="material-symbols-outlined">zoom_in</span>
          </button>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="absolute bottom-[320px] left-0 right-0 flex justify-center gap-4 px-4 z-20">
        <button className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-white/10 backdrop-blur-xl border border-white/20 py-4 text-white font-semibold">
          <span className="material-symbols-outlined">mic</span>
          Voice Describe
        </button>
        <button className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-[#0df26c] py-4 text-slate-900 font-bold shadow-[0_0_20px_rgba(13,242,108,0.4)]">
          <span className="material-symbols-outlined">add_task</span>
          Snap to Log
        </button>
      </div>

      {/* Bottom Sheet Macro Breakdown */}
      <div className="relative z-30 flex flex-col rounded-t-xl bg-[#f5f8f7] p-6 shadow-2xl border-t border-[#0df26c]/20">
        <div className="mx-auto mb-4 h-1.5 w-12 rounded-full bg-slate-300"></div>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-extrabold">Instant Estimate</h2>
            <p className="text-sm text-slate-500">Based on visual volume</p>
          </div>
          <div className="text-right">
            <span className="text-3xl font-black text-[#0df26c]">{scannedFood.calories}</span>
            <span className="text-sm font-bold text-slate-500 uppercase ml-1">kcal</span>
          </div>
        </div>
        {/* Macros Grid */}
        <div className="grid grid-cols-3 gap-4 mb-6">
          <div className="rounded-xl bg-[#0df26c]/10 p-4 border border-[#0df26c]/20">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500 mb-1">Protein</p>
            <p className="text-lg font-bold">{scannedFood.protein}g</p>
            <div className="mt-2 h-1 w-full rounded-full bg-slate-200"><div className="h-1 rounded-full bg-[#0df26c]" style={{width:'30%'}}></div></div>
          </div>
          <div className="rounded-xl bg-blue-500/10 p-4 border border-blue-500/20">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500 mb-1">Carbs</p>
            <p className="text-lg font-bold">{scannedFood.carbs}g</p>
            <div className="mt-2 h-1 w-full rounded-full bg-slate-200"><div className="h-1 rounded-full bg-blue-500" style={{width:'65%'}}></div></div>
          </div>
          <div className="rounded-xl bg-orange-500/10 p-4 border border-orange-500/20">
            <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500 mb-1">Fats</p>
            <p className="text-lg font-bold">{scannedFood.fats}g</p>
            <div className="mt-2 h-1 w-full rounded-full bg-slate-200"><div className="h-1 rounded-full bg-orange-500" style={{width:'45%'}}></div></div>
          </div>
        </div>
        {/* Insight Pill */}
        <div className="flex items-center gap-3 rounded-lg bg-slate-100 p-3 mb-4">
          <span className="material-symbols-outlined text-[#0df26c]">info</span>
          <p className="text-xs leading-tight text-slate-600">{scannedFood.insight}</p>
        </div>
      </div>

      {/* Bottom Navigation */}
      <div className="flex border-t border-slate-200 bg-[#f5f8f7] px-4 pb-8 pt-2">
        <Link to="/scanner" className="flex flex-1 flex-col items-center justify-end gap-1 text-[#0df26c]">
          <span className="material-symbols-outlined text-[28px]" style={{fontVariationSettings:"'FILL' 1"}}>photo_camera</span>
          <p className="text-[10px] font-bold uppercase">Scanner</p>
        </Link>
        <Link to="/dashboard" className="flex flex-1 flex-col items-center justify-end gap-1 text-slate-400">
          <span className="material-symbols-outlined text-[28px]">home</span>
          <p className="text-[10px] font-bold uppercase">Home</p>
        </Link>
        <Link to="/pro" className="flex flex-1 flex-col items-center justify-end gap-1 text-slate-400">
          <span className="material-symbols-outlined text-[28px]">insights</span>
          <p className="text-[10px] font-bold uppercase">Analytics</p>
        </Link>
        <Link to="/profile" className="flex flex-1 flex-col items-center justify-end gap-1 text-slate-400">
          <span className="material-symbols-outlined text-[28px]">person</span>
          <p className="text-[10px] font-bold uppercase">Profile</p>
        </Link>
      </div>
    </div>
  );
};

export default AIMealScanner;
