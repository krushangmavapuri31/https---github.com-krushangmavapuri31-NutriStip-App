import React from 'react';
import { Link } from 'react-router-dom';

const CommunityFeed = () => {
  const posts = [
    { user: 'Sarah Chen', avatar: '🧑‍🍳', time: '2h ago', text: 'Just meal prepped for the entire week! 🥗 Mediterranean bowls are a game changer.', likes: 42, comments: 8, image: null },
    { user: 'Mike Johnson', avatar: '💪', time: '4h ago', text: 'Hit my protein goal for 30 days straight! Thank you NutriSnap Pro for the AI coaching.', likes: 128, comments: 24, image: null },
    { user: 'Priya Nair', avatar: '🌿', time: '6h ago', text: 'Discovered an amazing vegan protein smoothie recipe through the app — 45g protein!!', likes: 67, comments: 15, image: null },
  ];

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen pb-24">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-[#f5f8f7]/80 backdrop-blur-md px-6 py-4">
        <div className="flex items-center justify-between">
          <Link to="/dashboard" className="flex items-center justify-center size-10 rounded-full bg-slate-200/50">
            <span className="material-symbols-outlined">arrow_back</span>
          </Link>
          <h1 className="text-lg font-bold">Community</h1>
          <button className="flex items-center justify-center size-10 rounded-full bg-[#0df26c]/10 text-[#065f46]">
            <span className="material-symbols-outlined">edit</span>
          </button>
        </div>
      </header>

      {/* Stories Ring */}
      <div className="px-6 py-2 flex gap-4 overflow-x-auto" style={{scrollbarWidth:'none'}}>
        {['🏋️ Workout', '🥑 Recipes', '🏆 Streak', '🧘 Wellness', '📊 Progress'].map((s, i) => (
          <div key={i} className="flex flex-col items-center gap-1 min-w-[64px]">
            <div className="size-16 rounded-full bg-gradient-to-br from-[#0df26c] to-[#065f46] p-0.5">
              <div className="size-full rounded-full bg-[#f5f8f7] flex items-center justify-center text-2xl">{s.split(' ')[0]}</div>
            </div>
            <span className="text-[10px] font-medium text-slate-500">{s.split(' ')[1]}</span>
          </div>
        ))}
      </div>

      {/* Posts */}
      <div className="px-6 space-y-4 mt-4">
        {posts.map((post, i) => (
          <div key={i} className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
            <div className="flex items-center gap-3 mb-3">
              <div className="size-10 rounded-full bg-[#0df26c]/10 flex items-center justify-center text-xl">{post.avatar}</div>
              <div className="flex-1">
                <p className="font-bold text-sm">{post.user}</p>
                <p className="text-xs text-slate-400">{post.time}</p>
              </div>
              <button className="text-slate-400"><span className="material-symbols-outlined">more_horiz</span></button>
            </div>
            <p className="text-sm leading-relaxed mb-4">{post.text}</p>
            <div className="flex items-center gap-6 pt-3 border-t border-slate-100">
              <button className="flex items-center gap-1.5 text-slate-500 hover:text-red-500 transition-colors">
                <span className="material-symbols-outlined text-xl">favorite</span>
                <span className="text-xs font-bold">{post.likes}</span>
              </button>
              <button className="flex items-center gap-1.5 text-slate-500 hover:text-[#0df26c] transition-colors">
                <span className="material-symbols-outlined text-xl">chat_bubble</span>
                <span className="text-xs font-bold">{post.comments}</span>
              </button>
              <button className="flex items-center gap-1.5 text-slate-500 hover:text-blue-500 transition-colors ml-auto">
                <span className="material-symbols-outlined text-xl">bookmark</span>
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Bottom Nav */}
      <div className="fixed bottom-0 left-0 right-0 bg-white/90 backdrop-blur-xl border-t border-slate-100 px-6 pb-6 pt-3 flex items-center justify-between z-50">
        <Link to="/dashboard" className="flex flex-col items-center gap-1 text-slate-400"><span className="material-symbols-outlined">home</span><span className="text-[10px] font-bold">HOME</span></Link>
        <Link to="/community" className="flex flex-col items-center gap-1 text-[#0df26c]"><span className="material-symbols-outlined" style={{fontVariationSettings:"'FILL' 1"}}>groups</span><span className="text-[10px] font-bold">COMMUNITY</span></Link>
        <div className="relative -top-6"><Link to="/scanner" className="size-14 bg-[#0df26c] text-slate-900 rounded-full flex items-center justify-center shadow-lg shadow-[#0df26c]/40"><span className="material-symbols-outlined text-3xl">add</span></Link></div>
        <Link to="/pro" className="flex flex-col items-center gap-1 text-slate-400"><span className="material-symbols-outlined">workspace_premium</span><span className="text-[10px] font-bold">PRO</span></Link>
        <Link to="/profile" className="flex flex-col items-center gap-1 text-slate-400"><span className="material-symbols-outlined">person</span><span className="text-[10px] font-bold">PROFILE</span></Link>
      </div>
    </div>
  );
};

export default CommunityFeed;
