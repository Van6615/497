import { useState, useRef, useEffect } from 'react';

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';

const usCities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Seattle', 'Denver', 'Boston', 'Miami', 'Atlanta', 'Minneapolis', 'Portland', 'Las Vegas', 'Eau Claire', 'Shanghai', 'Beijing'];
const occasions = ['Commute', 'Business', 'Sport', 'Date', 'Friends', 'Casual', 'Party'];
const styles = ['Minimalist', 'Vintage', 'Street', 'Elegant', 'Sporty', 'Business-casual'];
const biasOptions = [{ value: 'cold', label: 'Cold-sensitive (-5°C)' }, { value: 'normal', label: 'Normal' }, { value: 'heat', label: 'Heat-sensitive (+5°C)' }];

export default function AIStylingAdvisor() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  
  // Photo related state
  const [photoFile, setPhotoFile] = useState(null);
  const [photoPreview, setPhotoPreview] = useState(null);
  const [photoAnalysis, setPhotoAnalysis] = useState(null);
  const [analyzingPhoto, setAnalyzingPhoto] = useState(false);
  
  // User and form state
  const [userId, setUserId] = useState(null);
  
  // 🔥 新增：基础信息 State (用于 Step 1 创建用户)
  const [basicInfo, setBasicInfo] = useState({
    name: '',
    height: '',
    weight: ''
  });

  // Step 2 表单 State
  const [form, setForm] = useState({ city: '', occasion: '', style: [], bias: 'normal', gender: '' });
  
  // Result state
  const [weather, setWeather] = useState(null);
  const [outfit, setOutfit] = useState(null);
  const [events, setEvents] = useState([]);
  const [aestheticScore, setAestheticScore] = useState(null);
  const [error, setError] = useState(null);
  
  const fileInputRef = useRef(null);

  useEffect(() => {
    const storedId = localStorage.getItem('current_user_id');
    if (storedId) {
      setUserId(storedId);
    }
  }, []);

  const handlePhotoUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setPhotoFile(file);
      const reader = new FileReader();
      reader.onloadend = () => setPhotoPreview(reader.result);
      reader.readAsDataURL(file);
      setPhotoAnalysis(null);
      setError(null);
    }
  };

  // --- Step 1: Upload photo, create profile, trigger AI ---
  const analyzePhoto = async () => {
    // 1. 基础校验
    if (!photoFile) {
      alert("Please select a photo first.");
      return;
    }
    if (!basicInfo.name || !basicInfo.height || !basicInfo.weight) {
      alert("Please fill in your basic information (Name, Height, Weight).");
      return;
    }

    setAnalyzingPhoto(true);
    setError(null);

    try {
      // 2. 构造表单数据 (使用用户输入的真实数据)
      const formData = new FormData();
      formData.append('name', basicInfo.name);
      formData.append('height', basicInfo.height);
      formData.append('weight', basicInfo.weight);
      formData.append('style_preferences', 'Casual'); // 初始默认值，Step 2 会有更详细的选择
      formData.append('photo', photoFile);

      // 3. 调用创建接口
      console.log("Creating user profile...");
      const createRes = await fetch(`${API_BASE_URL}/api/user_profile/`, {
        method: 'POST',
        body: formData,
      });

      if (!createRes.ok) {
        const errData = await createRes.json();
        throw new Error(errData.detail?.[0]?.msg || "Failed to create profile");
      }
      
      const userData = await createRes.json();
      const newUserId = userData.id;
      
      setUserId(newUserId);
      localStorage.setItem('current_user_id', newUserId);
      console.log("User ID:", newUserId);

      // 4. 调用分析接口
      console.log("Analyzing photo...");
      const analyzeRes = await fetch(`${API_BASE_URL}/api/user_profile/${newUserId}/analyze`, {
        method: 'POST'
      });

      if (!analyzeRes.ok) throw new Error("AI analysis failed");
      const analysisData = await analyzeRes.json();

      // 5. 数据映射
      setPhotoAnalysis({
        bodyType: analysisData.body_type || 'Unknown',
        skinTone: analysisData.skin_tone || 'Unknown',
        proportions: 'Analyzed by AI',
        recommendedColors: ['Based on ' + (analysisData.skin_tone || 'skin tone')],
        avoidColors: ['Checking contrast'],
        tips: `Detected gender: ${analysisData.gender || 'N/A'}. Thermo pref: ${analysisData.thermo_pref || 'Normal'}`
      });

      // 自动填入性别
      if (analysisData.gender) {
        const g = analysisData.gender.toLowerCase();
        setForm(prev => ({ ...prev, gender: g.startsWith('f') ? 'F' : 'M' }));
      }

    } catch (err) {
      console.error(err);
      setError(err.message || "Service unavailable.");
    } finally {
      setAnalyzingPhoto(false);
    }
  };

  // --- Step 2 -> 3: Generate Outfit ---
  const generateOutfit = async () => {
    if (!form.city || !form.occasion || !form.gender) { 
      alert('Please fill in City, Gender and Occasion'); 
      return; 
    }
    
    const currentId = userId || localStorage.getItem('current_user_id');
    if (!currentId) {
      alert("Please finish Step 1 first.");
      setStep(1);
      return;
    }

    setLoading(true);
    setError(null);
    setEvents([]);
    setOutfit(null);
    setAestheticScore(null);

    try {
      const payload = {
        action: "OUTFIT.GENERATE",
        tags: [`user:${currentId}`],
        payload: {
          city: form.city,
          occasion: form.occasion,
          gender: form.gender,
          bias: form.bias,
        }
      };

      setEvents(prev => [...prev, { emitted_by: 'CLIENT', note: 'Sending request...', status: 'pending' }]);

      const res = await fetch(`${API_BASE_URL}/api/command`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await res.json();

      if (!res.ok || data.status === 'ERROR') {
        throw new Error(data.message || "Server error");
      }

      if (data.events) {
        setEvents(data.events.map(e => ({ ...e, status: 'complete' })));
      }

      const outfitRaw = data.data.outfit;
      const matchesRaw = data.data.matches || [];
      const aestheticRaw = data.data.aesthetic;

      const weatherEvent = data.events.find(e => e.emitted_by === 'WEATHER.FETCH' || e.emitted_by === 'WEATHER.MANUAL');
      if (weatherEvent) {
        setWeather({ 
          desc: weatherEvent.note, 
          city: form.city, 
          temp_f: outfitRaw.temp_range_c 
        });
      } else {
        setWeather({ desc: 'Weather data loaded', city: form.city, temp_f: outfitRaw.temp_range_c });
      }

      const mergedSlots = outfitRaw.slots.map(slot => {
        const match = matchesRaw.find(m => m.category === slot.category);
        let productInfo = {
          name: slot.desc,
          color: 'N/A',
          material: 'N/A',
          price: 'N/A',
          buy_url: '#',
          image_url: `https://via.placeholder.com/300?text=${slot.category}`
        };

        if (match && match.product) {
          productInfo = {
            ...productInfo,
            name: match.product.name || slot.desc,
            color: match.product.color,
            material: match.product.material,
            price: match.product.price || 'N/A',
            buy_url: match.product.buy_url || match.product.buy_link || '#',
            image_url: match.product.image_url || productInfo.image_url
          };
        }

        return {
          category: slot.category,
          product: productInfo
        };
      });

      setOutfit({
        slots: mergedSlots,
        reason: outfitRaw.reason,
        temp_range: outfitRaw.temp_range_c
      });

      if (aestheticRaw) {
        setAestheticScore({
          score: aestheticRaw.score,
          feedback: aestheticRaw.critique || "Looks good!",
        });
      }

      setStep(3);

    } catch (err) {
      console.error(err);
      setError(err.message || "Failed to generate outfit");
      setEvents(prev => [...prev, { emitted_by: 'ERROR', note: 'Generation failed', status: 'error' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="max-w-4xl mx-auto p-4">
        <header className="text-center py-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-pink-400 via-purple-400 to-indigo-400 bg-clip-text text-transparent">AI Smart Styling Advisor</h1>
          <p className="text-slate-400 mt-2">Personalized outfit recommendations powered by AI</p>
        </header>

        {error && (
          <div className="bg-red-500/20 border border-red-500 text-red-200 px-4 py-3 rounded-xl mb-6 text-center">
            {error}
          </div>
        )}

        <div className="flex justify-center gap-4 mb-8">
          {[1, 2, 3].map(s => (
            <div key={s} className={`flex items-center gap-2 ${step >= s ? 'text-purple-400' : 'text-slate-600'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${step >= s ? 'bg-purple-500 text-white' : 'bg-slate-700 text-slate-500'}`}>{s}</div>
              <span className="hidden sm:inline text-sm">{s === 1 ? 'Photo Analysis' : s === 2 ? 'Preferences' : 'Your Outfit'}</span>
            </div>
          ))}
        </div>

        {step === 1 && (
          <div className="bg-slate-800/50 backdrop-blur rounded-2xl p-6 border border-slate-700">
            <h2 className="text-xl font-semibold text-white mb-4">📸 Step 1: Create Profile & Upload Photo</h2>
            <p className="text-slate-400 text-sm mb-6">Please enter your basic info and upload a full-body photo for AI analysis.</p>
            
            <div className="flex flex-col md:flex-row gap-6">
              
              {/* Left Column: Inputs & Upload */}
              <div className="flex-1 space-y-4">
                
                {/* 🔥 新增：基础信息输入框 */}
                <div className="grid grid-cols-1 gap-4">
                  <div>
                    <label className="block text-slate-400 text-xs mb-1">Name</label>
                    <input 
                      type="text" 
                      placeholder="Enter your name" 
                      value={basicInfo.name}
                      onChange={e => setBasicInfo({...basicInfo, name: e.target.value})}
                      className="w-full bg-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-slate-400 text-xs mb-1">Height (cm)</label>
                      <input 
                        type="number" 
                        placeholder="175" 
                        value={basicInfo.height}
                        onChange={e => setBasicInfo({...basicInfo, height: e.target.value})}
                        className="w-full bg-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
                      />
                    </div>
                    <div>
                      <label className="block text-slate-400 text-xs mb-1">Weight (kg)</label>
                      <input 
                        type="number" 
                        placeholder="65" 
                        value={basicInfo.weight}
                        onChange={e => setBasicInfo({...basicInfo, weight: e.target.value})}
                        className="w-full bg-slate-700 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-purple-500"
                      />
                    </div>
                  </div>
                </div>

                <div onClick={() => fileInputRef.current?.click()} className="border-2 border-dashed border-slate-600 rounded-xl p-6 text-center cursor-pointer hover:border-purple-500 transition-colors mt-4">
                  {photoPreview ? (
                    <img src={photoPreview} alt="Preview" className="max-h-48 mx-auto rounded-lg" />
                  ) : (
                    <div className="text-slate-500">
                      <p className="text-2xl mb-2">📷</p>
                      <p className="text-sm">Click to upload photo</p>
                    </div>
                  )}
                </div>
                <input ref={fileInputRef} type="file" accept="image/*" onChange={handlePhotoUpload} className="hidden" />
                
                {photoPreview && !photoAnalysis && (
                  <button onClick={analyzePhoto} disabled={analyzingPhoto} className="w-full py-3 bg-gradient-to-r from-pink-500 to-purple-500 text-white rounded-xl font-semibold hover:opacity-90 disabled:opacity-50 transition-opacity">
                    {analyzingPhoto ? '🔍 Creating & Analyzing...' : '✨ Analyze with AI'}
                  </button>
                )}
              </div>

              {/* Right Column: Results */}
              <div className="flex-1">
                {photoAnalysis ? (
                  <div className="bg-slate-700/50 rounded-xl p-5 h-full">
                    <h3 className="text-lg font-semibold text-purple-400 mb-4">📊 AI Analysis Results</h3>
                    <div className="space-y-3 text-sm">
                      <div><span className="text-slate-400">Body Type:</span> <span className="text-white ml-2 capitalize font-bold">{photoAnalysis.bodyType}</span></div>
                      <div><span className="text-slate-400">Skin Tone:</span> <span className="text-white ml-2 capitalize font-bold">{photoAnalysis.skinTone}</span></div>
                      <div><span className="text-slate-400">Analysis:</span> <span className="text-white ml-2">{photoAnalysis.proportions}</span></div>
                      <div className="pt-2 border-t border-slate-600">
                        <span className="text-slate-400 block mb-1">AI Tips:</span> 
                        <p className="text-slate-300 italic">{photoAnalysis.tips}</p>
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="bg-slate-800/30 rounded-xl p-5 h-full flex items-center justify-center text-slate-600 text-sm">
                    Analysis results will appear here...
                  </div>
                )}
              </div>
            </div>

            <div className="flex gap-3 mt-6">
              <button 
                onClick={() => setStep(2)} 
                disabled={!photoAnalysis} // Must analyze first
                className={`flex-1 py-3 rounded-xl font-semibold transition-colors ${photoAnalysis ? 'bg-slate-700 text-white hover:bg-slate-600' : 'bg-slate-800 text-slate-600 cursor-not-allowed'}`}
              >
                Continue →
              </button>
            </div>
          </div>
        )}

        {/* Step 2 and 3 remain mostly the same structure */}
        {step === 2 && (
          <div className="bg-slate-800/50 backdrop-blur rounded-2xl p-6 border border-slate-700">
            <h2 className="text-xl font-semibold text-white mb-6">⚙️ Style Preferences</h2>
            
            <div className="grid md:grid-cols-2 gap-6">
              <div>
                <label className="block text-slate-400 text-sm mb-2">City *</label>
                <select value={form.city} onChange={e => setForm({...form, city: e.target.value})} className="w-full bg-slate-700 text-white rounded-xl px-4 py-3 border border-slate-600 focus:border-purple-500 focus:outline-none">
                  <option value="">Select your city</option>
                  {usCities.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>

              <div>
                <label className="block text-slate-400 text-sm mb-2">Gender *</label>
                <div className="flex gap-3">
                  {['M', 'F', 'Other'].map(g => (
                    <button key={g} onClick={() => setForm({...form, gender: g})} className={`flex-1 py-3 rounded-xl font-medium transition-colors ${form.gender === g ? 'bg-purple-500 text-white' : 'bg-slate-700 text-slate-300 hover:bg-slate-600'}`}>
                      {g === 'M' ? 'Male' : g === 'F' ? 'Female' : 'Other'}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="block text-slate-400 text-sm mb-2">Occasion *</label>
                <select value={form.occasion} onChange={e => setForm({...form, occasion: e.target.value})} className="w-full bg-slate-700 text-white rounded-xl px-4 py-3 border border-slate-600 focus:border-purple-500 focus:outline-none">
                  <option value="">Select occasion</option>
                  {occasions.map(o => <option key={o} value={o}>{o}</option>)}
                </select>
              </div>

              <div>
                <label className="block text-slate-400 text-sm mb-2">Temperature Sensitivity</label>
                <select value={form.bias} onChange={e => setForm({...form, bias: e.target.value})} className="w-full bg-slate-700 text-white rounded-xl px-4 py-3 border border-slate-600 focus:border-purple-500 focus:outline-none">
                  {biasOptions.map(b => <option key={b.value} value={b.value}>{b.label}</option>)}
                </select>
              </div>

              <div className="md:col-span-2">
                <label className="block text-slate-400 text-sm mb-2">Style Preferences (select multiple)</label>
                <div className="flex flex-wrap gap-2">
                  {styles.map(s => (
                    <button key={s} onClick={() => setForm({...form, style: form.style.includes(s) ? form.style.filter(x => x !== s) : [...form.style, s]})} className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${form.style.includes(s) ? 'bg-purple-500 text-white' : 'bg-slate-700 text-slate-300 hover:bg-slate-600'}`}>
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="flex gap-3 mt-8">
              <button onClick={() => setStep(1)} className="px-6 py-3 bg-slate-700 text-white rounded-xl font-semibold hover:bg-slate-600 transition-colors">← Back</button>
              <button onClick={generateOutfit} disabled={loading} className="flex-1 py-3 bg-gradient-to-r from-pink-500 to-purple-500 text-white rounded-xl font-semibold hover:opacity-90 disabled:opacity-50 transition-opacity">
                {loading ? '✨ Generating...' : '✨ Generate Outfit'}
              </button>
            </div>
          </div>
        )}

        {step === 3 && outfit && (
          <div className="space-y-6">
            <div className="bg-slate-800/50 backdrop-blur rounded-2xl p-6 border border-slate-700">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-white">🎨 Your Personalized Outfit</h2>
                {weather && (
                  <div className="flex items-center gap-2 bg-slate-700/50 px-4 py-2 rounded-full">
                    <span className="text-2xl">{weather.desc.includes('Rain') ? '🌧️' : weather.desc.includes('Cloud') ? '☁️' : '☀️'}</span>
                    <span className="text-white font-medium">{weather.temp_f}</span>
                    <span className="text-slate-400 text-sm">{weather.city}</span>
                  </div>
                )}
              </div>

              {aestheticScore && (
                <div className="flex items-center gap-4 mb-6 p-4 bg-slate-700/30 rounded-xl">
                  <div className="text-center">
                    <div className={`text-3xl font-bold ${aestheticScore.score >= 8 ? 'text-green-400' : aestheticScore.score >= 6 ? 'text-yellow-400' : 'text-red-400'}`}>{aestheticScore.score}/10</div>
                    <div className="text-xs text-slate-400">Style Score</div>
                  </div>
                  <div className="flex-1 text-sm text-slate-300">{aestheticScore.feedback}</div>
                </div>
              )}

              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
                {outfit.slots.map((slot, i) => (
                  <div key={i} className="bg-slate-700/50 rounded-xl overflow-hidden group hover:ring-2 hover:ring-purple-500 transition-all">
                    <div className="aspect-square bg-slate-600 overflow-hidden">
                      <img src={slot.product.image_url} alt={slot.product.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform" onError={(e) => e.target.src = 'https://via.placeholder.com/200?text=' + slot.category} />
                    </div>
                    <div className="p-3">
                      <div className="text-xs text-purple-400 font-medium">{slot.category}</div>
                      <div className="text-white text-sm font-medium truncate" title={slot.product.name}>{slot.product.name}</div>
                      <div className="text-slate-400 text-xs truncate">{slot.product.color !== 'N/A' ? slot.product.color : ''} {slot.product.material !== 'N/A' ? '• ' + slot.product.material : ''}</div>
                      <div className="flex items-center justify-between mt-2">
                        {slot.product.price !== 'N/A' && <span className="text-green-400 font-semibold">${slot.product.price}</span>}
                        {slot.product.buy_url !== '#' && (
                          <a href={slot.product.buy_url} target="_blank" rel="noreferrer" className="text-xs bg-purple-500/20 text-purple-400 px-2 py-1 rounded hover:bg-purple-500/30">Buy</a>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-6 p-4 bg-slate-700/30 rounded-xl">
                <p className="text-slate-300 text-sm">💡 <span className="text-white">{outfit.reason}</span></p>
                <p className="text-slate-400 text-xs mt-2">Recommended temperature range: {outfit.temp_range}</p>
              </div>

              <div className="flex gap-3 mt-6">
                <button onClick={() => { setOutfit(null); setStep(2); }} className="flex-1 py-3 bg-slate-700 text-white rounded-xl font-semibold hover:bg-slate-600 transition-colors">🔄 Try Another</button>
                <button onClick={() => alert('Outfit saved!')} className="flex-1 py-3 bg-gradient-to-r from-pink-500 to-purple-500 text-white rounded-xl font-semibold hover:opacity-90 transition-opacity">💾 Save Outfit</button>
              </div>
            </div>

            <div className="bg-slate-800/50 backdrop-blur rounded-2xl p-6 border border-slate-700">
              <h3 className="text-lg font-semibold text-white mb-4">📋 Event Timeline</h3>
              <div className="space-y-3">
                {events.map((event, i) => (
                  <div key={i} className="flex items-center gap-3 text-sm">
                    <div className={`w-2 h-2 rounded-full ${event.status === 'complete' ? 'bg-green-400' : event.status === 'error' ? 'bg-red-400' : 'bg-yellow-400 animate-pulse'}`} />
                    <span className="text-purple-400 font-mono text-xs w-36">{event.emitted_by}</span>
                    <span className="text-slate-300">{event.note}</span>
                  </div>
                ))}
              </div>
            </div>

            <button onClick={() => { setStep(2); setOutfit(null); setEvents([]); }} className="w-full py-3 bg-slate-800/50 text-slate-400 rounded-xl font-semibold hover:bg-slate-700 transition-colors border border-slate-700">← Back to Preferences</button>
          </div>
        )}
      </div>
    </div>
  );
}