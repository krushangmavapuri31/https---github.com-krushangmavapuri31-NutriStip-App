import React, { useState } from 'react';
import { Link } from 'react-router-dom';

const DailyMealPlan = () => {
  const [selectedDay, setSelectedDay] = useState(1);
  const days = [
    { label: 'Mon', date: 12 }, { label: 'Tue', date: 13 }, { label: 'Wed', date: 14 },
    { label: 'Thu', date: 15 }, { label: 'Fri', date: 16 }, { label: 'Sat', date: 17 },
  ];

  const meals = [
    {
      time: '08:00 AM', type: 'Breakfast', icon: 'wb_twilight', active: true,
      name: 'Avocado Toast & Egg', details: '350 kcal • 12g Protein • 15 mins',
      image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuDEcQTfKvPzWwjBJqFuMaR2Aa33AkNmdgn2BWcRZ3IaXwZ7IGPuG8cZPaGuVt3uPVzP4Vqt3AomCuO4sA4jIA7XPcDpGmmitz4i-yTnW5HkfkEdKiUJS9Axdeb9XuBjVZ7iyeT6mqcWDK_-samCur-kfko4VRNClW6G19jrXFiXIrQGdi5jg48ynfhxx32HhJpPfr1xxWyVpMnxKqSD_WDTAWV29IfG-ttLgAzasnu0cszdS1vWjPOmHvV7hn7sax-ShfS_137JQOI',
      full: true,
    },
    {
      time: '10:30 AM', type: 'Snack 1', icon: 'nutrition', active: false,
      name: 'Greek Yogurt & Berries', details: '180 kcal • 15g Protein',
      image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuDn6P2Z3c97wv_d_haz9E32QGsREDXGJgyHsbgo2zqXeLX2EH0EOXCukPVDRgA7RN714oN9BMWSNx7l3h0r7nFdVsd6wDxjqzXMGw-pYykAtuCHT_TA2IDMhV7en0UhzWaUwAjuIDuYg-ifEPpPmWSwT3L_QSKpRCVSHjMRewXF4zpmztYQvtJKZQaKgEvoXsUziP2MeAN2MueVoI1Ha4scmD0HN2PsZhc-Xx-HxN9XRrHtlwewmtr6ZPh9_3uY7SyznfZs27kdWRg',
      full: false,
    },
    {
      time: '01:30 PM', type: 'Lunch', icon: 'light_mode', active: false,
      name: 'Mediterranean Quinoa Bowl', details: '480 kcal • 18g Protein • 20 mins',
      image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBQW331BSIr85OM7t0dA4bxC9pQ2Zx1fZzjICjZyi_tyO58utIluYz0KC7AGjDm8UHDFj8igcCDTddSDIpJs0CvLFeLeJb7pcVU-TK2zOUDHaeA4QdESQWV89sxTW7H7cMTtuq92YubZRFEYtk-2Oz1q4mrDtzj0VcxwNvuGlEPEEbCZUFmstQYH2i4PO8rK33wLD38Fe81XYGFbPVWKHshG2po3iobtPOc3qazvHYuTQdC3H1F_Mmfhm95t7LZRfUnzvO9SoQo3FA',
      full: true,
    },
    {
      time: '07:00 PM', type: 'Dinner', icon: 'nights_stay', active: false,
      name: 'Grilled Salmon & Asparagus', details: '520 kcal • 34g Protein • 25 mins',
      image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBSBIumIwlEuZ339tn7eD4GrSqpjUhfQFtP-CgnoZPteNxpE_qerG_yH1tfnV2F0LfRZT2KX-BziJn1wfzbMxL-I4iG9IHDil996jVJXgwIvpobwpZC5j8PnfracbvzuzFFoobBhDcY-FZrHJxeYOyXiIp0OUhyqrOadtxPeH7XNLwdt4g6yLM7dMsL3AOR-NfsUi4y6ROh7QaGPnuuSdyv8il2ZSZ5sPa2Bb9VMUVOGnboZ9gZlNZem3gktTVS73uHX1K3rsl0Q-0',
      full: true,
    },
  ];

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen flex flex-col">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-[#f5f8f7]/80 backdrop-blur-md px-4 pt-4 pb-2">
        <div className="flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center justify-center size-10 rounded-full bg-slate-200/50">
            <span className="material-symbols-outlined">arrow_back</span>
          </Link>
          <h1 className="text-lg font-bold">Daily Meal Plan</h1>
          <button className="flex items-center justify-center size-10 rounded-full bg-slate-200/50 text-[#0df26c]">
            <span className="material-symbols-outlined">calendar_today</span>
          </button>
        </div>
        {/* Date Picker */}
        <div className="flex gap-3 py-4 overflow-x-auto" style={{scrollbarWidth:'none'}}>
          {days.map((d, i) => (
            <button key={i} onClick={() => setSelectedDay(i)}
              className={`flex flex-col items-center justify-center min-w-[56px] h-20 rounded-2xl transition-all ${
                selectedDay === i ? 'bg-[#0df26c] text-[#102217]' : 'bg-slate-200/50'
              }`}
            >
              <p className={`text-xs ${selectedDay === i ? 'font-medium' : 'opacity-60'}`}>{d.label}</p>
              <p className="text-lg font-bold">{d.date}</p>
              {selectedDay === i && <div className="size-1.5 bg-[#102217] rounded-full mt-1"></div>}
            </button>
          ))}
        </div>
      </header>

      {/* Meal Timeline */}
      <main className="flex-1 px-4 pb-56">
        <div className="relative">
          <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-slate-200 -z-10"></div>
          {meals.map((meal, i) => (
            <div key={i} className="flex gap-4 mb-8">
              <div className="relative">
                <div className={`size-8 rounded-full flex items-center justify-center ring-4 ring-[#f5f8f7] ${
                  meal.active ? 'bg-[#0df26c] text-[#102217]' : 'bg-slate-200 text-slate-500'
                }`}>
                  <span className="material-symbols-outlined text-sm font-bold">{meal.icon}</span>
                </div>
              </div>
              <div className="flex-1">
                <p className={`text-sm font-semibold mb-1 ${meal.active ? 'text-[#0df26c]' : 'opacity-60'}`}>{meal.time} • {meal.type}</p>
                {meal.full ? (
                  <div className="bg-white rounded-xl overflow-hidden shadow-sm border border-slate-100">
                    <div className="relative h-32 bg-cover bg-center" style={{backgroundImage:`url('${meal.image}')`}}>
                      <button className="absolute top-2 right-2 size-8 bg-black/40 backdrop-blur-md rounded-full text-white flex items-center justify-center">
                        <span className="material-symbols-outlined text-lg">swap_horiz</span>
                      </button>
                    </div>
                    <div className="p-4">
                      <h3 className="font-bold text-lg">{meal.name}</h3>
                      <p className="text-sm opacity-70 mb-3">{meal.details}</p>
                      <button className={`w-full py-2 font-bold rounded-lg transition-transform active:scale-95 ${
                        meal.active ? 'bg-[#0df26c] text-[#102217]' : 'bg-slate-200'
                      }`}>
                        {meal.active ? 'Cook Now' : 'View Recipe'}
                      </button>
                    </div>
                  </div>
                ) : (
                  <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-100 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="size-12 rounded-lg bg-cover bg-center" style={{backgroundImage:`url('${meal.image}')`}}></div>
                      <div>
                        <h3 className="font-bold">{meal.name}</h3>
                        <p className="text-xs opacity-70">{meal.details}</p>
                      </div>
                    </div>
                    <button className="size-8 text-slate-400"><span className="material-symbols-outlined">swap_horiz</span></button>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </main>

      {/* Bottom Nutritional Summary */}
      <div className="fixed bottom-0 left-0 right-0 z-20">
        <div className="bg-white border-t border-slate-100 p-4 rounded-t-3xl shadow-[0_-8px_30px_rgb(0,0,0,0.05)]">
          <div className="flex justify-between items-center mb-4">
            <h4 className="font-bold text-sm uppercase tracking-wider opacity-60">Daily Progress</h4>
            <p className="text-sm font-bold">1,530 / 1,800 kcal</p>
          </div>
          <div className="flex gap-4">
            {[{name:'Protein',val:'79g/120g',pct:'65%',color:'bg-[#0df26c]'},{name:'Carbs',val:'142g/200g',pct:'71%',color:'bg-blue-400'},{name:'Fats',val:'45g/60g',pct:'75%',color:'bg-amber-400'}].map(m=>(
              <div key={m.name} className="flex-1">
                <div className="flex justify-between text-xs mb-1"><span>{m.name}</span><span className="font-bold">{m.val}</span></div>
                <div className="h-1.5 w-full bg-slate-100 rounded-full overflow-hidden"><div className={`h-full ${m.color}`} style={{width:m.pct}}></div></div>
              </div>
            ))}
          </div>
        </div>
        <nav className="bg-[#f5f8f7] border-t border-slate-100 px-6 py-2 flex justify-between items-center">
          <Link to="/meal-plan" className="flex flex-col items-center gap-1 text-[#0df26c]">
            <span className="material-symbols-outlined">calendar_month</span><span className="text-[10px] font-bold">Plan</span>
          </Link>
          <Link to="/dashboard" className="flex flex-col items-center gap-1 text-slate-400">
            <span className="material-symbols-outlined">home</span><span className="text-[10px] font-medium">Home</span>
          </Link>
          <div className="relative -top-6">
            <Link to="/scanner" className="size-14 bg-[#0df26c] text-[#102217] rounded-full flex items-center justify-center shadow-lg shadow-[#0df26c]/20">
              <span className="material-symbols-outlined text-3xl">add</span>
            </Link>
          </div>
          <Link to="/pro" className="flex flex-col items-center gap-1 text-slate-400">
            <span className="material-symbols-outlined">workspace_premium</span><span className="text-[10px] font-medium">Pro</span>
          </Link>
          <Link to="/profile" className="flex flex-col items-center gap-1 text-slate-400">
            <span className="material-symbols-outlined">person</span><span className="text-[10px] font-medium">Profile</span>
          </Link>
        </nav>
      </div>
    </div>
  );
};

export default DailyMealPlan;
