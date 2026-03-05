import { useState, useRef, useEffect } from 'react';

// ================= API Configuration =================
const API_BASE_URL = 'http://127.0.0.1:8000';

const usCities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Seattle', 'Denver', 'Boston', 'Miami', 'Atlanta', 'Minneapolis', 'Portland', 'Las Vegas', 'Eau Claire', 'Shanghai', 'Beijing'];
const occasions = ['Commute', 'Business', 'Sport', 'Date', 'Friends', 'Casual', 'Party'];
const styles = ['Minimalist', 'Vintage', 'Street', 'Elegant', 'Sporty', 'Business-casual'];
const biasOptions = [{ value: 'cold', label: 'Cold-sensitive (-5°C)' }, { value: 'normal', label: 'Normal' }, { value: 'heat', label: 'Heat-sensitive (+5°C)' }];

// 🔥 Modification 1: Removed Gemini from the list, kept OpenAI and Doubao
const aiModels = [
  { value: 'openai', label: 'OpenAI (GPT-4o)' },
  { value: 'doubao', label: 'Doubao' }
];

export default function AIStylingAdvisor() {
  const [step, setStep] = useState(0); 
  const [authMode, setAuthMode] = useState('login'); 
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // User Data
  const [userId, setUserId] = useState(null);
  const [userInfo, setUserInfo] = useState({ name: '', username: '' });

  // Forms
  const [loginForm, setLoginForm] = useState({ username: '', password: '' });
  const [registerForm, setRegisterForm] = useState({ 
    username: '', password: '', name: '', height: '', weight: '', style_preferences: 'Casual' 
  });
  
  // State for selected AI Model
  const [prefForm, setPrefForm] = useState({ city: '', occasion: '', style: [], bias: 'normal', gender: '' });
  const [selectedModel, setSelectedModel] = useState('openai'); 

  // Photo & Analysis
  const [photoFile, setPhotoFile] = useState(null);
  const [photoPreview, setPhotoPreview] = useState(null);
  const [photoAnalysis, setPhotoAnalysis] = useState(null);

  // Results
  const [weather, setWeather] = useState(null);
  const [outfit, setOutfit] = useState(null);
  const [generatedImage, setGeneratedImage] = useState(null); // Store AI generated image
  const [events, setEvents] = useState([]);
  const [aestheticScore, setAestheticScore] = useState(null);

  const fileInputRef = useRef(null);

  useEffect(() => {
    const storedId = localStorage.getItem('current_user_id');
    const storedName = localStorage.getItem('current_user_name');
    if (storedId) {
      setUserId(storedId);
      setUserInfo(prev => ({ ...prev, name: storedName || 'User' }));
      setStep(2);
    }
  }, []);

  const handlePhotoUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      setPhotoFile(file);
      const reader = new FileReader();
      reader.onloadend = () => setPhotoPreview(reader.result);
      reader.readAsDataURL(file);
      setError(null);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('current_user_id');
    localStorage.removeItem('current_user_name');
    setUserId(null);
    setStep(0);
    setOutfit(null);
    setPhotoPreview(null);
    setPhotoAnalysis(null);
    setLoginForm({ username: '', password: '' });
  };

  const handleLogin = async () => {
    if (!loginForm.username || !loginForm.password) {
      setError("Please enter username and password");
      return;
    }
    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE_URL}/api/user_profile/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginForm)
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || "Login failed");
      }
      
      const data = await res.json();
      setUserId(data.user_id);
      setUserInfo({ name: data.name, username: loginForm.username });
      localStorage.setItem('current_user_id', data.user_id);
      localStorage.setItem('current_user_name', data.name);
      setStep(2); 
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegisterAndAnalyze = async () => {
    if (!registerForm.username || !registerForm.password || !registerForm.name || !registerForm.height || !registerForm.weight) {
      setError("Please fill in all basic info fields.");
      return;
    }
    if (!photoFile) {
      setError("Please upload a full-body photo for AI analysis.");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('username', registerForm.username);
      formData.append('password', registerForm.password);
      formData.append('name', registerForm.name);
      formData.append('height', registerForm.height);
      formData.append('weight', registerForm.weight);
      formData.append('style_preferences', registerForm.style_preferences);
      formData.append('photo', photoFile);

      console.log("Registering user...");
      const createRes = await fetch(`${API_BASE_URL}/api/user_profile/`, {
        method: 'POST',
        body: formData,
      });

      if (!createRes.ok) {
        const errData = await createRes.json();
        throw new Error(errData.detail || "Registration failed. Username might be taken.");
      }

      const userData = await createRes.json();
      const newUserId = userData.id;

      setUserId(newUserId);
      setUserInfo({ name: userData.name, username: userData.username });
      localStorage.setItem('current_user_id', newUserId);
      localStorage.setItem('current_user_name', userData.name);

      console.log("Triggering AI analysis...");
      const analyzeRes = await fetch(`${API_BASE_URL}/api/user_profile/${newUserId}/analyze`, {
        method: 'POST'
      });
      
      if (!analyzeRes.ok) throw new Error("Profile created but AI analysis failed.");
      
      const analysisData = await analyzeRes.json();

      setPhotoAnalysis({
        bodyType: analysisData.body_type || 'Analyzing...',
        skinTone: analysisData.skin_tone || 'Analyzing...',
        gender: analysisData.gender || 'Unknown',
        tips: `AI detected: ${analysisData.gender}, ${analysisData.body_type}. Thermo: ${analysisData.thermo_pref}`
      });

      if (analysisData.gender) {
        const g = analysisData.gender.toLowerCase();
        setPrefForm(prev => ({ ...prev, gender: g.startsWith('f') ? 'F' : 'M' }));
      }

      setAuthMode('success_analysis'); 

    } catch (err) {
      console.error(err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const generateOutfit = async () => {
    if (!prefForm.city || !prefForm.occasion || !prefForm.gender) {
      alert("Please fill in City, Gender and Occasion");
      return;
    }

    setLoading(true);
    setEvents([]);
    setOutfit(null);
    setGeneratedImage(null); // Reset image
    setAestheticScore(null);
    setError(null);

    try {
      // 1. Construct Payload
      const payload = {
        action: "OUTFIT.GENERATE",
        tags: [`user:${userId}`],
        payload: {
          city: prefForm.city,
          occasion: prefForm.occasion,
          gender: prefForm.gender,
          bias: prefForm.bias,
          // Critical: Configure Image Generation based on selection
          image: {
            render: true,
            provider: selectedModel, // 'openai' or 'doubao'
            style: 'fashion lookbook, high quality'
          }
        }
      };

      setEvents(prev => [...prev, { emitted_by: 'CLIENT', note: `Requesting outfit via ${selectedModel.toUpperCase()}...`, status: 'pending' }]);

      // 2. Call API
      const res = await fetch(`${API_BASE_URL}/api/command`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const data = await res.json();

      if (!res.ok || data.status === 'ERROR') {
        throw new Error(data.message || "Outfit generation failed");
      }

      if (data.events) {
        setEvents(data.events.map(e => ({ ...e, status: 'complete' })));
      }

      const outfitRaw = data.data.outfit;
      const matchesRaw = data.data.matches || [];
      const aestheticRaw = data.data.aesthetic;

      // Add full debugging logs ↓
      console.log('==================');
      console.log('🔍 Full Diagnosis');
      console.log('==================');
      console.log('AI Slots:', outfitRaw.slots);
      console.log('API Matches:', matchesRaw);

      outfitRaw.slots.forEach(slot => {
        const match = matchesRaw.find(m => m.category === slot.category);
        console.log(`\nCategory: ${slot.category}`);
        console.log(`  AI Description: ${slot.desc}`);
        console.log(`  Match Found: ${match ? '✅ YES' : '❌ NO'}`);
        if (match) {
          console.log(`  Product Name: ${match.product?.name}`);
          console.log(`  Image: ${match.product?.image_url}`);
        } else {
          console.log(`  ⚠️ No matching data found for ${slot.category}!`);
        }
      });
      console.log('==================');
      
      // Handle Generated Image
      if (data.data.image) {
        if (data.data.image.b64) {
          setGeneratedImage(`data:image/png;base64,${data.data.image.b64}`);
        } else if (data.data.image.url) {
          setGeneratedImage(data.data.image.url);
        }
      }

      const weatherEvent = data.events.find(e => e.emitted_by === 'WEATHER.FETCH');
      setWeather({
        desc: weatherEvent ? weatherEvent.note : 'Weather data loaded',
        city: prefForm.city,
        temp: outfitRaw.temp_range_c 
      });

      const mergedSlots = outfitRaw.slots.map(slot => {
        console.log('🔍 Processing Category:', slot.category);
        console.log('📦 All Matches:', matchesRaw);
        console.log('---');

        // Category name fallback/mapping
        let searchCategory = slot.category;
        if (slot.category === 'OUTERWEAR') searchCategory = 'OUTER';
        if (slot.category === 'OUTER') searchCategory = 'OUTERWEAR';

        const match = matchesRaw.find(m => 
          m.category === slot.category || m.category === searchCategory
        );

        let productInfo = {
          name: slot.desc,
          image_url: `https://via.placeholder.com/300?text=${slot.category}`,
          price: 'N/A',
          buy_url: '#'
        };
          
        if (match && match.product) {
          productInfo = {
            ...productInfo,
            name: match.product.name || slot.desc,
            color: match.product.color,
            material: match.product.material,
            price: match.product.price || 'N/A',
            buy_url: match.product.buy_link || match.product.buy_url || '#',
            image_url: match.product.image_url || productInfo.image_url
          };
        }
        
        return { category: slot.category, product: productInfo };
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
      setError(err.message);
      setEvents(prev => [...prev, { emitted_by: 'ERROR', note: 'Failed', status: 'error' }]);
    } finally {
      setLoading(false);
    }
  };

  // --- AI Smart Auto-Fill ---
  const handleSmartFill = async () => {
    setLoading(true);
    try {
      const now = new Date();
      const hour = now.getHours();
      const day = now.getDay(); 
      let smartOccasion = 'Casual';

      if (day >= 1 && day <= 5 && hour >= 8 && hour <= 18) {
        smartOccasion = 'Business'; 
      } else if ((day === 5 || day === 6) && hour >= 19) {
        smartOccasion = 'Party';    
      } else if (day === 0 || day === 6) {
        smartOccasion = 'Friends';  
      } else if (hour < 8) {
        smartOccasion = 'Commute';  
      }

      let detectedCity = prefForm.city;
      try {
        const res = await fetch('https://ipapi.co/json/');
        const data = await res.json();
        if (data.city) {
          detectedCity = data.city;
          if (!usCities.includes(data.city)) {
            // Note: usCities is const, so we can't update it directly here without state. 
            // In a real app, 'cities' should be a state variable. 
            // For now, we just use the detected city in the form.
          }
        }
      } catch (e) {
        console.warn("Location detection failed, using default.");
      }

      setPrefForm(prev => ({
        ...prev,
        city: detectedCity,
        occasion: smartOccasion,
        bias: 'normal'
      }));

      alert(`🤖 AI Detected Context:\n📍 Location: ${detectedCity}\n📅 Time: ${now.toLocaleDateString('en-US', {weekday: 'long'})} ${hour}:00\n✨ Suggestion: ${smartOccasion}`);

    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 text-white font-sans selection:bg-purple-500 selection:text-white">
      <div className="max-w-4xl mx-auto p-4">
        
        <header className="flex justify-between items-center py-6 border-b border-slate-700/50 mb-8">
          <div>
            <h1 className="text-3xl font-bold bg-gradient-to-r from-pink-400 to-purple-400 bg-clip-text text-transparent cursor-pointer" onClick={() => setStep(0)}>
              AI Smart Stylist
            </h1>
            {userId && <p className="text-xs text-slate-400 mt-1">Hello, {userInfo.name}</p>}
          </div>
          {userId && (
            <button onClick={handleLogout} className="text-sm bg-slate-800 hover:bg-slate-700 px-4 py-2 rounded-lg transition-colors">
              Logout
            </button>
          )}
        </header>

        {error && (
          <div className="mb-6 p-4 bg-red-500/20 border border-red-500/50 rounded-xl text-red-200 text-center animate-pulse">
            ⚠️ {error}
          </div>
        )}

        {/* === STEP 0: Auth Selection === */}
        {step === 0 && (
          <div className="max-w-md mx-auto bg-slate-800/50 backdrop-blur-xl p-8 rounded-2xl border border-slate-700 shadow-2xl">
            <h2 className="text-2xl font-bold mb-6 text-center">Welcome</h2>
            <div className="flex bg-slate-900/50 rounded-lg p-1 mb-8">
              <button onClick={() => { setAuthMode('login'); setError(null); }} className={`flex-1 py-2 rounded-md text-sm font-semibold transition-all ${authMode === 'login' ? 'bg-purple-600 text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}>Login</button>
              <button onClick={() => { setAuthMode('register'); setError(null); }} className={`flex-1 py-2 rounded-md text-sm font-semibold transition-all ${authMode === 'register' || authMode === 'success_analysis' ? 'bg-purple-600 text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}>New Account</button>
            </div>

            {authMode === 'login' && (
              <div className="space-y-5 animate-fade-in">
                <div><label className="block text-xs text-slate-400 mb-1 ml-1">USERNAME</label><input type="text" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-4 py-3 focus:ring-2 focus:ring-purple-500 outline-none transition-all" value={loginForm.username} onChange={e => setLoginForm({...loginForm, username: e.target.value})} /></div>
                <div><label className="block text-xs text-slate-400 mb-1 ml-1">PASSWORD</label><input type="password" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-4 py-3 focus:ring-2 focus:ring-purple-500 outline-none transition-all" value={loginForm.password} onChange={e => setLoginForm({...loginForm, password: e.target.value})} /></div>
                <button onClick={handleLogin} disabled={loading} className="w-full py-3.5 bg-gradient-to-r from-purple-600 to-pink-600 rounded-xl font-bold hover:opacity-90 transition-opacity disabled:opacity-50 shadow-lg shadow-purple-500/20">{loading ? 'Logging in...' : 'Sign In'}</button>
              </div>
            )}

            {authMode === 'register' && (
              <div className="space-y-4 animate-fade-in">
                <div className="grid grid-cols-2 gap-4">
                  <div><label className="block text-xs text-slate-400 mb-1">USERNAME</label><input type="text" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-3 py-2 text-sm outline-none focus:border-purple-500" value={registerForm.username} onChange={e => setRegisterForm({...registerForm, username: e.target.value})} /></div>
                  <div><label className="block text-xs text-slate-400 mb-1">PASSWORD</label><input type="password" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-3 py-2 text-sm outline-none focus:border-purple-500" value={registerForm.password} onChange={e => setRegisterForm({...registerForm, password: e.target.value})} /></div>
                </div>
                <div><label className="block text-xs text-slate-400 mb-1">DISPLAY NAME</label><input type="text" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-3 py-2 text-sm outline-none focus:border-purple-500" value={registerForm.name} onChange={e => setRegisterForm({...registerForm, name: e.target.value})} /></div>
                <div className="grid grid-cols-2 gap-4">
                  <div><label className="block text-xs text-slate-400 mb-1">HEIGHT (cm)</label><input type="number" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-3 py-2 text-sm outline-none focus:border-purple-500" value={registerForm.height} onChange={e => setRegisterForm({...registerForm, height: e.target.value})} /></div>
                  <div><label className="block text-xs text-slate-400 mb-1">WEIGHT (kg)</label><input type="number" className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-3 py-2 text-sm outline-none focus:border-purple-500" value={registerForm.weight} onChange={e => setRegisterForm({...registerForm, weight: e.target.value})} /></div>
                </div>
                <div className="pt-2"><label className="block text-xs text-slate-400 mb-2">FULL BODY PHOTO (For AI Analysis)</label><div onClick={() => fileInputRef.current?.click()} className="border-2 border-dashed border-slate-600 bg-slate-700/20 rounded-xl p-4 text-center cursor-pointer hover:border-purple-500 hover:bg-slate-700/40 transition-all group">{photoPreview ? (<img src={photoPreview} alt="Preview" className="h-24 mx-auto rounded shadow-lg" />) : (<div className="text-slate-500 group-hover:text-purple-400 transition-colors"><span className="text-2xl block mb-1">📸</span><span className="text-xs">Click to upload</span></div>)}</div><input ref={fileInputRef} type="file" accept="image/*" onChange={handlePhotoUpload} className="hidden" /></div>
                <button onClick={handleRegisterAndAnalyze} disabled={loading} className="w-full py-3.5 mt-2 bg-gradient-to-r from-pink-500 to-purple-600 rounded-xl font-bold hover:opacity-90 transition-opacity disabled:opacity-50 shadow-lg shadow-pink-500/20">{loading ? 'Creating & Analyzing...' : 'Create Account'}</button>
              </div>
            )}

            {authMode === 'success_analysis' && photoAnalysis && (
              <div className="text-center animate-fade-in">
                <div className="w-16 h-16 bg-green-500/20 rounded-full flex items-center justify-center mx-auto mb-4"><span className="text-2xl">✅</span></div>
                <h2 className="text-2xl font-bold text-white">Success!</h2>
                <p className="text-slate-400 text-sm mt-2 mb-6">AI analysis complete.</p>
                <div className="bg-slate-700/50 p-4 rounded-xl text-left mb-6 border border-slate-600">
                  <div className="grid grid-cols-2 gap-4 mb-2">
                    <div><p className="text-xs text-slate-400">BODY TYPE</p><p className="font-bold capitalize">{photoAnalysis.bodyType}</p></div>
                    <div><p className="text-xs text-slate-400">SKIN TONE</p><p className="font-bold capitalize">{photoAnalysis.skinTone}</p></div>
                  </div>
                  <div className="pt-2 border-t border-slate-600 mt-2"><p className="text-xs text-slate-400">AI SUMMARY</p><p className="text-sm text-slate-300 italic">{photoAnalysis.tips}</p></div>
                </div>
                <button onClick={() => setStep(2)} className="w-full py-3.5 bg-slate-700 hover:bg-slate-600 text-white rounded-xl font-bold transition-colors">Continue to Styling →</button>
              </div>
            )}
          </div>
        )}

        {/* === STEP 2: Preferences === */}
        {step === 2 && (
          <div className="bg-slate-800/50 backdrop-blur rounded-2xl p-8 border border-slate-700 animate-fade-in">
            <div className="flex justify-between items-center mb-8">
              <h2 className="text-2xl font-bold flex items-center gap-3">
                <span className="bg-purple-600 w-8 h-8 rounded-full flex items-center justify-center text-sm">1</span>
                Configure Your Occasion
              </h2>
              {/* 🔥 AI Smart Fill Button */}
              <button 
                onClick={handleSmartFill} 
                disabled={loading}
                className="flex items-center gap-2 bg-gradient-to-r from-indigo-500 to-purple-500 hover:opacity-90 text-white px-4 py-2 rounded-xl text-sm font-bold shadow-lg transition-all transform hover:scale-105"
              >
                <span>✨ AI Auto-Fill</span>
              </button>
            </div>
            
            <div className="grid md:grid-cols-2 gap-8">
              <div>
                <label className="block text-slate-400 text-sm mb-2 font-bold">📍 Where are you?</label>
                <select value={prefForm.city} onChange={e => setPrefForm({...prefForm, city: e.target.value})} className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-4 py-3 outline-none focus:border-purple-500 transition-colors cursor-pointer">
                  <option value="">Select City</option>
                  {usCities.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              
              <div><label className="block text-slate-400 text-sm mb-2 font-bold">👔 What's the occasion?</label><select value={prefForm.occasion} onChange={e => setPrefForm({...prefForm, occasion: e.target.value})} className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-4 py-3 outline-none focus:border-purple-500 transition-colors cursor-pointer"><option value="">Select Occasion</option>{occasions.map(o => <option key={o} value={o}>{o}</option>)}</select></div>
              <div><label className="block text-slate-400 text-sm mb-2 font-bold">👤 Styling for</label><div className="flex bg-slate-700/50 rounded-xl p-1 border border-slate-600">{['M', 'F'].map(g => (<button key={g} onClick={() => setPrefForm({...prefForm, gender: g})} className={`flex-1 py-2 rounded-lg text-sm font-bold transition-all ${prefForm.gender === g ? 'bg-purple-600 text-white shadow' : 'text-slate-400 hover:text-white'}`}>{g === 'M' ? 'Male' : 'Female'}</button>))}</div></div>
              <div><label className="block text-slate-400 text-sm mb-2 font-bold">🌡️ Temperature Bias</label><select value={prefForm.bias} onChange={e => setPrefForm({...prefForm, bias: e.target.value})} className="w-full bg-slate-700/50 border border-slate-600 rounded-xl px-4 py-3 outline-none focus:border-purple-500 transition-colors cursor-pointer">{biasOptions.map(b => <option key={b.value} value={b.value}>{b.label}</option>)}</select></div>
            </div>

            {/* 🔥 Modification 2: Layout changed to grid-cols-2 */}
            <div className="mt-8 pt-6 border-t border-slate-700/50">
              <label className="block text-slate-400 text-sm mb-3 font-bold">🤖 Choose AI Generator</label>
              <div className="grid grid-cols-2 gap-3">
                {aiModels.map(model => (
                  <button
                    key={model.value}
                    onClick={() => setSelectedModel(model.value)}
                    className={`py-3 px-4 rounded-xl text-sm font-semibold transition-all border ${
                      selectedModel === model.value 
                        ? 'bg-purple-600/20 border-purple-500 text-white shadow-[0_0_15px_rgba(168,85,247,0.3)]' 
                        : 'bg-slate-700/30 border-slate-600 text-slate-400 hover:bg-slate-700/50 hover:border-slate-500'
                    }`}
                  >
                    {model.label}
                  </button>
                ))}
              </div>
            </div>

            <button onClick={generateOutfit} disabled={loading} className="w-full mt-10 py-4 bg-gradient-to-r from-pink-500 to-purple-600 rounded-xl font-bold hover:opacity-90 disabled:opacity-50 shadow-lg shadow-purple-500/20 transition-all text-lg">
              {loading ? `✨ Designing with ${selectedModel === 'doubao' ? 'Doubao': 'GPT'}...` : '✨ Generate Outfit'}
            </button>
          </div>
        )}

        {/* === STEP 3: Result === */}
        {step === 3 && outfit && (
          <div className="space-y-6 animate-fade-in">
            <div className="bg-slate-800/50 backdrop-blur rounded-2xl p-6 border border-slate-700">
              <div className="flex justify-between items-center mb-6"><h2 className="text-2xl font-bold text-white flex items-center gap-3"><span className="bg-green-500 w-8 h-8 rounded-full flex items-center justify-center text-sm">2</span>Your AI Lookbook</h2><div className="bg-slate-700/80 px-4 py-2 rounded-full text-sm text-slate-300 border border-slate-600 flex items-center gap-2"><span>🌤️</span> {weather?.temp_f} • {weather?.desc}</div></div>
              
              {/* Generated Image Display */}
              {generatedImage && (
                <div className="mb-8 rounded-2xl overflow-hidden border border-slate-600/50 shadow-2xl relative group">
                  <img src={generatedImage} alt="AI Generated Outfit" className="w-full h-auto max-h-[500px] object-cover" />
                  <div className="absolute bottom-0 left-0 right-0 bg-black/60 backdrop-blur-sm p-4 translate-y-full group-hover:translate-y-0 transition-transform">
                    <p className="text-xs text-slate-300 font-mono">Generated by {selectedModel.toUpperCase()}</p>
                  </div>
                </div>
              )}

              <div className="grid grid-cols-2 md:grid-cols-5 gap-4">{outfit.slots.map((slot, i) => {
                // Fallback images for each category
                const fallbackImages = {
                  'TOP': 'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600&q=80',
                  'BOTTOM': 'https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=600&q=80',
                  'OUTERWEAR': 'https://images.unsplash.com/photo-1551028719-00167b16eac5?w=600&q=80',
                  'SHOES': 'https://images.unsplash.com/photo-1549298916-b41d501d3772?w=600&q=80',
                  'ACCESSORY': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600&q=80'
                };
                
                return (<div key={i} className="bg-slate-700/30 rounded-xl overflow-hidden group hover:ring-2 hover:ring-purple-500 transition-all border border-slate-600/50"><div className="aspect-square bg-slate-600/50 relative"><img src={slot.product.image_url} alt={slot.product.name} className="w-full h-full object-cover transition-transform group-hover:scale-105" onError={(e) => {
                  // Try fallback image first, then placeholder if that fails too
                  if (e.target.src !== fallbackImages[slot.category]) {
                    e.target.src = fallbackImages[slot.category] || fallbackImages['TOP'];
                  } else {
                    e.target.src = `https://via.placeholder.com/600x750/4A5568/FFFFFF?text=${slot.category}`;
                  }
                }} /><div className="absolute top-2 left-2 bg-black/60 backdrop-blur px-2 py-1 rounded text-[10px] font-bold text-purple-300">{slot.category}</div></div><div className="p-3"><p className="text-sm font-medium text-white truncate" title={slot.product.name}>{slot.product.name}</p><div className="flex justify-between items-end mt-2">{slot.product.price !== 'N/A' && <p className="text-green-400 text-xs font-mono font-bold">${slot.product.price}</p>}{slot.product.buy_url !== '#' && (<a href={slot.product.buy_url} target="_blank" rel="noreferrer" className="text-[10px] bg-white/10 hover:bg-white/20 px-2 py-1 rounded text-white transition-colors">BUY ↗</a>)}</div></div></div>);
              })}</div>
              <div className="mt-6 p-5 bg-gradient-to-r from-slate-800 to-slate-800/50 border border-purple-500/20 rounded-xl relative overflow-hidden"><div className="absolute top-0 left-0 w-1 h-full bg-purple-500"></div><p className="text-purple-200 text-sm italic relative z-10 leading-relaxed"><span className="text-2xl text-purple-500 absolute -top-2 -left-2 opacity-50">"</span>{outfit.reason}</p></div>
              {aestheticScore && (<div className="mt-4 flex items-center justify-between p-4 bg-slate-900/30 rounded-xl border border-slate-700/50"><div className="flex items-center gap-3"><div className={`text-2xl font-bold ${aestheticScore.score >= 8 ? 'text-green-400' : 'text-yellow-400'}`}>{aestheticScore.score}/10</div><div className="text-xs text-slate-400">AI Style Score<br/><span className="text-slate-500">{aestheticScore.feedback}</span></div></div><div className="flex gap-3"><button onClick={() => setStep(2)} className="px-4 py-2 bg-slate-700 hover:bg-slate-600 rounded-lg text-sm font-bold transition-colors">🔄 Regenerate</button><button onClick={() => alert('Saved!')} className="px-4 py-2 bg-green-600 hover:bg-green-500 rounded-lg text-sm font-bold transition-colors">💾 Save</button></div></div>)}
            </div>
            <div className="p-4 rounded-xl bg-black/40 border border-slate-800 font-mono text-xs text-slate-500 space-y-1 max-h-32 overflow-y-auto"><p className="text-slate-600 mb-2 border-b border-slate-800 pb-1">SYSTEM LOGS:</p>{events.map((e, i) => (<div key={i} className="flex gap-2"><span className={e.status === 'error' ? 'text-red-500' : e.status === 'complete' ? 'text-green-500' : 'text-yellow-500'}>[{e.status.toUpperCase()}]</span><span className="text-purple-400">{e.emitted_by}:</span><span className="text-slate-400">{e.note}</span></div>))}</div>
          </div>
        )}

      </div>
    </div>
  );
}