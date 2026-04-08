import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';

const RecipeDetails = () => {
  const { id } = useParams();
  const [isFavorite, setIsFavorite] = useState(false);
  const [showSavedAnim, setShowSavedAnim] = useState(false);

  const recipe = {
    name: 'Mediterranean Quinoa Bowl',
    time: '20 mins', servings: '2', difficulty: 'Easy',
    calories: 480, protein: 18, carbs: 52, fats: 15,
    image: 'https://lh3.googleusercontent.com/aida-public/AB6AXuBQW331BSIr85OM7t0dA4bxC9pQ2Zx1fZzjICjZyi_tyO58utIluYz0KC7AGjDm8UHDFj8igcCDTddSDIpJs0CvLFeLeJb7pcVU-TK2zOUDHaeA4QdESQWV89sxTW7H7cMTtuq92YubZRFEYtk-2Oz1q4mrDtzj0VcxwNvuGlEPEEbCZUFmstQYH2i4PO8rK33wLD38Fe81XYGFbPVWKHshG2po3iobtPOc3qazvHYuTQdC3H1F_Mmfhm95t7LZRfUnzvO9SoQo3FA',
    ingredients: ['1 cup quinoa', '1 cucumber, diced', '1 cup cherry tomatoes', '½ cup kalamata olives', '200g feta cheese', '2 tbsp olive oil', 'Fresh herbs (parsley, mint)', 'Lemon juice, salt, pepper'],
    steps: ['Cook quinoa according to package instructions and let cool.', 'Dice cucumber, halve tomatoes, and crumble feta.', 'Combine all ingredients in a large bowl.', 'Drizzle with olive oil and lemon juice.', 'Season with salt, pepper, and fresh herbs. Toss gently.'],
  };

  const handleFavorite = () => {
    setIsFavorite(!isFavorite);
    if (!isFavorite) { setShowSavedAnim(true); setTimeout(() => setShowSavedAnim(false), 1500); }
  };

  return (
    <div className="bg-[#f5f8f7] font-[Inter] text-slate-900 min-h-screen pb-10">
      {/* Hero Image */}
      <div className="relative h-72 bg-cover bg-center" style={{backgroundImage:`url('${recipe.image}')`}}>
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent"></div>
        <div className="absolute top-4 left-4 right-4 flex justify-between">
          <Link to="/meal-plan" className="size-10 bg-black/40 backdrop-blur-md rounded-full flex items-center justify-center text-white"><span className="material-symbols-outlined">arrow_back</span></Link>
          <button onClick={handleFavorite} className={`size-10 rounded-full flex items-center justify-center backdrop-blur-md transition-all ${isFavorite ? 'bg-red-500 text-white' : 'bg-black/40 text-white'}`}>
            <span className="material-symbols-outlined" style={{fontVariationSettings: isFavorite ? "'FILL' 1" : "'FILL' 0"}}>favorite</span>
          </button>
        </div>
        {showSavedAnim && (
          <div className="absolute inset-0 flex items-center justify-center z-10">
            <div className="bg-white/90 backdrop-blur-xl px-6 py-3 rounded-xl shadow-lg animate-bounce">
              <span className="text-red-500 font-bold flex items-center gap-2"><span className="material-symbols-outlined" style={{fontVariationSettings:"'FILL' 1"}}>favorite</span> Saved!</span>
            </div>
          </div>
        )}
      </div>

      <div className="px-6 -mt-8 relative z-10 space-y-6">
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <h1 className="text-2xl font-black mb-2">{recipe.name}</h1>
          <div className="flex gap-4 text-sm text-slate-500 mb-4">
            <span className="flex items-center gap-1"><span className="material-symbols-outlined text-base">schedule</span>{recipe.time}</span>
            <span className="flex items-center gap-1"><span className="material-symbols-outlined text-base">group</span>{recipe.servings} servings</span>
            <span className="flex items-center gap-1"><span className="material-symbols-outlined text-base">signal_cellular_alt</span>{recipe.difficulty}</span>
          </div>
          <div className="grid grid-cols-4 gap-3">
            {[{l:'Calories',v:`${recipe.calories}`,u:'kcal',c:'bg-[#0df26c]/10 border-[#0df26c]/20'},{l:'Protein',v:`${recipe.protein}g`,u:'',c:'bg-blue-50 border-blue-200'},{l:'Carbs',v:`${recipe.carbs}g`,u:'',c:'bg-amber-50 border-amber-200'},{l:'Fats',v:`${recipe.fats}g`,u:'',c:'bg-orange-50 border-orange-200'}].map(m=>(
              <div key={m.l} className={`rounded-xl p-3 text-center border ${m.c}`}><p className="text-[10px] font-bold uppercase text-slate-500">{m.l}</p><p className="text-lg font-black">{m.v}{m.u && <span className="text-xs font-normal"> {m.u}</span>}</p></div>
            ))}
          </div>
        </div>

        {/* Ingredients */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <h3 className="font-bold text-lg mb-4">Ingredients</h3>
          <div className="space-y-2">
            {recipe.ingredients.map((ing, i) => (
              <div key={i} className="flex items-center gap-3 py-2"><div className="size-2 rounded-full bg-[#0df26c]"></div><span className="text-sm">{ing}</span></div>
            ))}
          </div>
        </div>

        {/* Steps */}
        <div className="bg-white rounded-2xl p-6 shadow-sm border border-slate-100">
          <h3 className="font-bold text-lg mb-4">Instructions</h3>
          <div className="space-y-4">
            {recipe.steps.map((step, i) => (
              <div key={i} className="flex gap-3">
                <div className="size-7 rounded-full bg-[#0df26c]/10 flex items-center justify-center shrink-0 text-[#065f46] font-bold text-sm">{i+1}</div>
                <p className="text-sm leading-relaxed pt-1">{step}</p>
              </div>
            ))}
          </div>
        </div>

        <button className="w-full bg-[#0df26c] hover:bg-[#0be664] text-[#1a2e23] font-bold py-4 rounded-xl shadow-[0_8px_30px_rgb(13,242,108,0.3)] transition-all active:scale-[0.98]">
          Log This Meal
        </button>
      </div>
    </div>
  );
};

export default RecipeDetails;
