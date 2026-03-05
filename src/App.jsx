import { useState, useRef, useEffect } from 'react';

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000'; // Adjust if your backend runs on a different port

const usCities = ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia', 'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Seattle', 'Denver', 'Boston', 'Miami', 'Atlanta', 'Minneapolis', 'Portland', 'Las Vegas', 'Eau Claire'];
const occasions = ['Commute', 'Business', 'Sport', 'Date', 'Friends', 'Casual'];
const styles = ['Minimalist', 'Vintage', 'Street', 'Elegant', 'Sporty', 'Business-casual'];
const biasOptions = [{ value: 'cold', label: 'Cold-sensitive (-5°F)' }, { value: 'normal', label: 'Normal' }, { value: 'heat', label: 'Heat-sensitive (+5°F)' }];

export default function AIStylingAdvisor() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [photoFile, setPhotoFile] = useState(null);
  const [photoPreview, setPhotoPreview] = useState(null);
  const [photoAnalysis, setPhotoAnalysis] = useState(null);
  const [analyzingPhoto, setAnalyzingPhoto] = useState(false);
  const [userId, setUserId] = useState(null);
  const [form, setForm] = useState({ city: '', occasion: '', style: [], bias: 'normal', gender: '' });
  const [weather, setWeather] = useState(null);
  const [outfit, setOutfit] = useState(null);
  const [events, setEvents] = useState([]);
  const [aestheticScore, setAestheticScore] = useState(null);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  // Load userId from localStorage on mount
  useEffect(() => {
    const storedUserId = localStorage.getItem('user_profile_id');
    if (storedUserId) {
      setUserId(storedUserId);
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

  const analyzePhoto = async () => {
    if (!photoFile) return;
    
    setAnalyzingPhoto(true);
    setError(null);
    
    try {
      // Step 1: Upload photo and create user profile
      const formData = new FormData();
      formData.append('name', 'User'); // Default name
      formData.append('height', '170'); // Default height
      formData.append('weight', '70'); // Default weight
      formData.append('style_preferences', form.style.join(',') || 'casual');
      formData.append('gender', form.gender || 'M');
      formData.append('photo', photoFile);

      const uploadResponse = await fetch(`${API_BASE_URL}/api/user_profile/`, {
        method: 'POST',
        body: formData,
      });

      if (!uploadResponse.ok) {
        throw new Error('Failed to upload photo');
      }

      const uploadData = await uploadResponse.json();
      const newUserId = uploadData.id;
      
      // Store userId in localStorage
      localStorage.setItem('user_profile_id', newUserId);
      setUserId(newUserId);

      // Step 2: Trigger AI analysis
      const analyzeResponse = await fetch(`${API_BASE_URL}/api/user_profile/${newUserId}/analyze`, {
        method: 'POST',
      });

      if (!analyzeResponse.ok) {
        throw new Error('Failed to analyze photo');
      }

      const analyzeData = await analyzeResponse.json();
      
      // Map backend snake_case to frontend camelCase
      const mappedAnalysis = {
        bodyType: analyzeData.body_type || 'N/A',
        skinTone: analyzeData.skin_tone || 'N/A',
        proportions: 'Analyzed from photo',
        recommendedColors: ['Based on skin tone', 'AI recommended'],
        avoidColors: ['Check analysis'],
        tips: `Body type: ${analyzeData.body_type || 'N/A'}, Skin tone: ${analyzeData.skin_tone || 'N/A'}`
      };

      // Update form with analyzed gender if available
      if (analyzeData.gender) {
        setForm(prev => ({ ...prev, gender: analyzeData.gender.toUpperCase().charAt(0) }));
      }

      setPhotoAnalysis(mappedAnalysis);
    } catch (err) {
      setError(err.message || 'Failed to analyze photo. Please try again.');
      console.error('Photo analysis error:', err);
    } finally {
      setAnalyzingPhoto(false);
    }
  };

  const generateOutfit = async () => {
    if (!form.city || !form.occasion || !form.gender) {
      alert('Please fill in all required fields');
      return;
    }

    setLoading(true);
    setEvents([]);
    setOutfit(null);
    setAestheticScore(null);
    setError(null);

    try {
      // Prepare request payload
      const payload = {
        trace_id: `web-${Date.now()}`,
        action: 'OUTFIT.GENERATE',
        tags: [
          `occasion:${form.occasion}`,
          `bias:${form.bias}`
        ],
        payload: {
          city: form.city,
          occasion: form.occasion,
          gender: form.gender,
        }
      };

      // Add user tag if userId exists
      if (userId) {
        payload.tags.push(`user:${userId}`);
      } else {
        // Fallback: include profile_public in payload
        payload.payload.profile_public = {
          style_tags: form.style,
          thermo_pref: form.bias === 'cold' ? 'cold' : form.bias === 'heat' ? 'hot' : 'normal',
          gender: form.gender,
        };
      }

      setEvents([{ emitted_by: 'REQUEST', note: 'Sending outfit generation request...', status: 'pending' }]);

      const response = await fetch(`${API_BASE_URL}/api/command`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || 'Failed to generate outfit');
      }

      const result = await response.json();

      if (result.status === 'ERROR') {
        throw new Error(result.message || 'Server returned an error');
      }

      // Update events from backend
      setEvents(result.events || []);

      // Extract outfit data
      const outfitData = result.data.outfit;
      const matches = result.data.matches || [];
      const aesthetic = result.data.aesthetic || { score: 8, feedback: 'Good outfit!' };

      // Extract weather info from events
      const weatherEvent = result.events?.find(e => e.emitted_by === 'WEATHER.FETCH' || e.emitted_by === 'WEATHER.MANUAL');
      if (weatherEvent) {
        const tempMatch = weatherEvent.note.match(/(\d+)℃/);
        if (tempMatch) {
          const tempC = parseInt(tempMatch[1]);
          const tempF = Math.round((tempC * 9/5) + 32);
          setWeather({
            temp_f: tempF,
            desc: weatherEvent.note.split(',')[1]?.trim() || 'Clear',
            city: form.city
          });
        }
      }

      // Transform slots to include product data
      const transformedSlots = outfitData.slots.map((slot, index) => {
        const matchedProduct = matches.find(m => m.category === slot.category);
        
        if (matchedProduct && matchedProduct.product) {
          return {
            category: slot.category,
            desc: slot.desc,
            product: {
              name: matchedProduct.product.name || slot.desc,
              color: matchedProduct.product.color || 'N/A',
              material: matchedProduct.product.material || 'N/A',
              image_url: matchedProduct.product.image_url || `https://via.placeholder.com/200?text=${slot.category}`,
              buy_url: matchedProduct.product.buy_url || matchedProduct.product.buy_link || '#',
              price: matchedProduct.product.price || 0,
              style_tags: matchedProduct.product.style_tags || []
            }
          };
        }
        
        // Fallback if no product match
        return {
          category: slot.category,
          desc: slot.desc,
          product: {
            name: slot.desc,
            color: 'N/A',
            material: 'N/A',
            image_url: `https://via.placeholder.com/200?text=${slot.category}`,
            buy_url: '#',
            price: 0,
            style_tags: []
          }
        };
      });

      setOutfit({
        slots: transformedSlots,
        reason: outfitData.reason,
        temp_range: outfitData.temp_range_c
      });

      setAestheticScore({
        score: aesthetic.score,
        feedback: aesthetic.critique || aesthetic.feedback || 'Looks great!',
        colorHarmony: 'Good',
        styleCohesion: 'Coordinated'
      });

      setStep(3);
    } catch (err) {
      setError(err.message || 'Failed to generate outfit. Please try again.');
      setEvents(prev => [...prev, { emitted_by: 'ERROR', note: err.message, status: 'error' }]);
      console.error('Outfit generation error:', err);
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
          <div className="mb-4 p-4 bg-red-500/20 border border-red-500 rounded-xl text-red-400">
            <p className="font-semibold">Error:</p>
            <p className="text-sm">{error}</p>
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
            <h2 className="text-xl font-semibold text-white mb-4">📸 Upload Your Photo (Optional)</h2>
            <p className="text-slate-400 text-sm mb-6">Upload a full-body photo for AI analysis of your body type, skin tone, and personalized recommendations.</p>
            
            <div className="flex flex-col md:flex-row gap-6">
              <div className="flex-1">
                <div onClick={() => fileInputRef.current?.click()} className="border-2 border-dashed border-slate-600 rounded-xl p-8 text-center cursor-pointer hover:border-purple-500 transition-colors">
                  {photoPreview ? (
                    <img src={photoPreview} alt="Preview" className="max-h-64 mx-auto rounded-lg" />
                  ) : (
                    <div className="text-slate-500">
                      <svg className="w-12 h-12 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" /></svg>
                      <p>Click to upload photo</p>
                      <p className="text-xs mt-1">JPG, PNG up to 10MB</p>
                    </div>
                  )}
                </div>
                <input ref={fileInputRef} type="file" accept="image/*" onChange={handlePhotoUpload} className="hidden" />
                {photoPreview && !photoAnalysis && (
                  <button onClick={analyzePhoto} disabled={analyzingPhoto} className="w-full mt-4 py-3 bg-gradient-to-r from-pink-500 to-purple-500 text-white rounded-xl font-semibold hover:opacity-90 disabled:opacity-50 transition-opacity">
                    {analyzingPhoto ? '🔍 Analyzing...' : '✨ Analyze with AI'}
                  </button>
                )}
              </div>

              {photoAnalysis && (
                <div className="flex-1 bg-slate-700/50 rounded-xl p-5">
                  <h3 className="text-lg font-semibold text-purple-400 mb-4">📊 AI Analysis Results</h3>
                  <div className="space-y-3 text-sm">
                    <div><span className="text-slate-400">Body Type:</span> <span className="text-white ml-2">{photoAnalysis.bodyType}</span></div>
                    <div><span className="text-slate-400">Skin Tone:</span> <span className="text-white ml-2">{photoAnalysis.skinTone}</span></div>
                    <div><span className="text-slate-400">Proportions:</span> <span className="text-white ml-2">{photoAnalysis.proportions}</span></div>
                    <div><span className="text-slate-400">Best Colors:</span> <div className="flex flex-wrap gap-1 mt-1">{photoAnalysis.recommendedColors.map(c => <span key={c} className="px-2 py-1 bg-green-500/20 text-green-400 rounded text-xs">{c}</span>)}</div></div>
                    <div><span className="text-slate-400">Avoid:</span> <div className="flex flex-wrap gap-1 mt-1">{photoAnalysis.avoidColors.map(c => <span key={c} className="px-2 py-1 bg-red-500/20 text-red-400 rounded text-xs">{c}</span>)}</div></div>
                    <div className="pt-2 border-t border-slate-600"><span className="text-slate-400">Tips:</span> <p className="text-white mt-1">{photoAnalysis.tips}</p></div>
                  </div>
                </div>
              )}
            </div>

            <div className="flex gap-3 mt-6">
              <button onClick={() => setStep(2)} className="flex-1 py-3 bg-slate-700 text-white rounded-xl font-semibold hover:bg-slate-600 transition-colors">
                {photoAnalysis ? 'Continue →' : 'Skip for now →'}
              </button>
            </div>
            <p className="text-xs text-slate-500 mt-4 text-center">🔒 Your photo is analyzed securely. Privacy first.</p>
          </div>
        )}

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
                    <span className="text-white font-medium">{weather.temp_f}°F</span>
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
                      <img src={slot.product.image_url} alt={slot.product.name} className="w-full h-full object-cover group-hover:scale-105 transition-transform" onError={(e) => e.currentTarget.src = 'https://via.placeholder.com/200?text=' + slot.category} />
                    </div>
                    <div className="p-3">
                      <div className="text-xs text-purple-400 font-medium">{slot.category}</div>
                      <div className="text-white text-sm font-medium truncate">{slot.product.name}</div>
                      <div className="text-slate-400 text-xs">{slot.product.color} • {slot.product.material}</div>
                      <div className="flex items-center justify-between mt-2">
                        <span className="text-green-400 font-semibold">${slot.product.price}</span>
                        <a href={slot.product.buy_url} target="_blank" rel="noopener noreferrer" className="text-xs bg-purple-500/20 text-purple-400 px-2 py-1 rounded hover:bg-purple-500/30">Buy</a>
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
                <button onClick={() => alert('Outfit saved! (Save feature coming soon)')} className="flex-1 py-3 bg-gradient-to-r from-pink-500 to-purple-500 text-white rounded-xl font-semibold hover:opacity-90 transition-opacity">💾 Save Outfit</button>
              </div>
            </div>

            {events.length > 0 && (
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
            )}

            <button onClick={() => { setStep(2); setOutfit(null); setEvents([]); }} className="w-full py-3 bg-slate-800/50 text-slate-400 rounded-xl font-semibold hover:bg-slate-700 transition-colors border border-slate-700">← Back to Preferences</button>
          </div>
        )}
      </div>
    </div>
  );
}
