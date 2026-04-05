import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  Upload, 
  RotateCcw, 
  Download, 
  Brain, 
  Activity, 
  Info,
  ChevronRight,
  Loader2,
  Image as ImageIcon
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const App = () => {
  const [selectedFile, setSelectedFile] = useState(null);
  const [noisyImg, setNoisyImg] = useState(null);
  const [denoisedImg, setDenoisedImg] = useState(null);
  const [originalImg, setOriginalImg] = useState(null);
  const [loading, setLoading] = useState(false);
  const [currentClass, setCurrentClass] = useState('');
  const [metrics, setMetrics] = useState({ psnr: '--', ssim: '--' });

  const loadRandomMRI = async () => {
    setLoading(true);
    try {
      const resp = await axios.get('/api/random-mri');
      const { aug_path, orig_path, class: cls } = resp.data;
      
      setCurrentClass(cls);
      setNoisyImg(`/api/image?path=${encodeURIComponent(aug_path)}`);
      setOriginalImg(`/api/image?path=${encodeURIComponent(orig_path)}`);
      
      // Perform denoising on the selected noisy image
      // We pass orig_path to get real metrics
      const noisyBlob = await fetch(`/api/image?path=${encodeURIComponent(aug_path)}`).then(r => r.blob());
      const formData = new FormData();
      formData.append('file', noisyBlob, 'mri.png');
      
      const denoiseResp = await axios.post(`/api/denoise?orig_path=${encodeURIComponent(orig_path)}`, formData);
      
      setDenoisedImg(denoiseResp.data.image);
      setMetrics(denoiseResp.data.metrics);
      
    } catch (err) {
      console.error("Error loading random MRI:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;
    
    setLoading(true);
    setNoisyImg(URL.createObjectURL(file));
    setOriginalImg(null); // No ground truth for user uploads
    
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const denoiseResp = await axios.post('/api/denoise', formData);
      
      setDenoisedImg(denoiseResp.data.image);
      setMetrics(denoiseResp.data.metrics);
      setCurrentClass('User Upload');
      
    } catch (err) {
      console.error("Error denosing upload:", err);
    } finally {
      setLoading(false);
    }
  };

  const downloadResult = () => {
    if (!denoisedImg) return;
    const link = document.createElement('a');
    link.href = denoisedImg;
    link.download = `denoised_mri_${currentClass}.png`;
    link.click();
  };

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-[#f8fafc]">
      {/* Sidebar */}
      <aside className="w-full md:w-80 glass-card m-4 rounded-3xl p-6 flex flex-col gap-8 z-10">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-clinical-500 rounded-xl text-white">
            <Brain size={24} />
          </div>
          <div>
            <h1 className="font-bold text-xl tracking-tight">NeuroClean</h1>
            <p className="text-xs text-slate-500 font-medium">Dr. N.G.P. IT - MRI Denoising</p>
          </div>
        </div>

        <div className="flex flex-col gap-4">
          <button 
            onClick={loadRandomMRI}
            disabled={loading}
            className="flex items-center justify-between p-4 bg-clinical-500 text-white rounded-2xl font-semibold shadow-lg shadow-clinical-200 transition-all hover:bg-clinical-600 active:scale-95 disabled:opacity-50"
          >
            <div className="flex items-center gap-3">
              <RotateCcw size={20} />
              <span>Load Random MRI</span>
            </div>
            <ChevronRight size={18} />
          </button>

          <label className="flex items-center justify-center p-4 bg-white border-2 border-dashed border-slate-200 rounded-2xl font-medium cursor-pointer transition-all hover:border-clinical-400 hover:bg-clinical-50 group">
            <div className="flex items-center gap-3 text-slate-600 group-hover:text-clinical-600 transition-colors">
              <Upload size={20} />
              <span>Upload MRI Scan</span>
            </div>
            <input type="file" className="hidden" onChange={handleFileUpload} accept="image/*" />
          </label>
        </div>

        <div className="space-y-4">
          <h2 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Session Info</h2>
          <div className="space-y-3">
            <InfoItem icon={<Activity size={16}/>} label="Class" value={currentClass || '--'} />
            <InfoItem icon={<ImageIcon size={16}/>} label="PSNR" value={metrics.psnr} />
            <InfoItem icon={<Activity size={16}/>} label="SSIM" value={metrics.ssim} />
          </div>
        </div>

        <div className="mt-auto">
          <button 
            onClick={downloadResult}
            disabled={!denoisedImg}
            className="w-full flex items-center justify-center gap-3 p-4 bg-slate-900 text-white rounded-2xl font-semibold transition-all hover:bg-slate-800 disabled:opacity-30 disabled:cursor-not-allowed"
          >
            <Download size={20} />
            <span>Download Result</span>
          </button>
        </div>
      </aside>

      {/* Main View */}
      <main className="flex-1 p-4 md:p-8 flex flex-col gap-6">
        <header className="flex justify-between items-center bg-white/50 p-4 rounded-2xl backdrop-blur-sm border border-white/40">
          <div className="flex items-center gap-2 text-slate-600 text-sm font-medium">
            <Info size={16} />
            <span>System Status: <span className="text-emerald-500">Online | SwinUNETR Core Active</span></span>
          </div>
          <div className="px-3 py-1 bg-clinical-100 text-clinical-700 rounded-lg text-xs font-bold">
            2026 STANDARDS COMPLIANT
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 flex-1">
          {/* Noisy Input */}
          <div className="flex flex-col gap-3">
            <h3 className="font-bold text-slate-700 flex items-center gap-2 px-2">
              <div className="w-2 h-2 rounded-full bg-amber-500"></div> Noisy Input
            </h3>
            <div className="mri-container glass-card flex items-center justify-center relative group">
              <AnimatePresence mode="wait">
                {noisyImg ? (
                  <motion.img 
                    key={noisyImg}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    src={noisyImg} 
                    className="w-full h-full object-contain" 
                  />
                ) : (
                  <div className="text-slate-300 flex flex-col items-center gap-3">
                    <ImageIcon size={64} />
                    <p className="font-medium">Waiting for input...</p>
                  </div>
                )}
              </AnimatePresence>
              {noisyImg && <div className="mri-label">RAW NOISY</div>}
            </div>
          </div>

          {/* Denoised Output */}
          <div className="flex flex-col gap-3">
            <h3 className="font-bold text-slate-700 flex items-center gap-2 px-2">
              <div className="w-2 h-2 rounded-full bg-clinical-500"></div> SwinUNETR Denoised
            </h3>
            <div className="mri-container glass-card flex items-center justify-center relative shadow-xl shadow-clinical-200/30">
              <AnimatePresence mode="wait">
                {loading ? (
                  <motion.div 
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="flex flex-col items-center gap-4 text-clinical-600"
                  >
                    <Loader2 className="animate-spin" size={48} />
                    <p className="font-bold tracking-wide">Processing...</p>
                  </motion.div>
                ) : denoisedImg ? (
                  <motion.img 
                    key={denoisedImg}
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    src={denoisedImg} 
                    className="w-full h-full object-contain" 
                  />
                ) : (
                  <div className="text-slate-300 flex flex-col items-center gap-3">
                    <Brain size={64} />
                    <p className="font-medium">Output</p>
                  </div>
                )}
              </AnimatePresence>
              {denoisedImg && !loading && <div className="mri-label bg-clinical-500/80">RECONSTRUCTED</div>}
            </div>
          </div>

          {/* Original Ground Truth */}
          <div className="flex flex-col gap-3">
            <h3 className="font-bold text-slate-700 flex items-center gap-2 px-2">
              <div className="w-2 h-2 rounded-full bg-emerald-500"></div> Ground Truth
            </h3>
            <div className="mri-container glass-card flex items-center justify-center relative group">
              <AnimatePresence mode="wait">
                {originalImg ? (
                  <motion.img 
                    key={originalImg}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    src={originalImg} 
                    className="w-full h-full object-contain" 
                  />
                ) : (
                  <div className="text-slate-300 flex flex-col items-center gap-3">
                    <ImageIcon size={64} />
                    <p className="font-medium">N/A for Uploads</p>
                  </div>
                )}
              </AnimatePresence>
              {originalImg && <div className="mri-label bg-emerald-500/80">CLEAN REFERENCE</div>}
            </div>
          </div>
        </div>

        {/* Comparison Details */}
        <section className="glass-card p-6 rounded-3xl grid grid-cols-1 md:grid-cols-3 gap-6">
          <MetricBox 
            title="Algorithm" 
            desc="Swin Transformer for Image Restoration (Medical)" 
            tag="MONAI CORE"
          />
          <MetricBox 
            title="Artifact Reduction" 
            desc="Denoising optimized for Alzheimer hippocampal regions." 
            tag="SSIM FOCUSED"
          />
          <MetricBox 
            title="Explainability" 
            desc="Grad-CAM analysis active for tissue preservation verification." 
            tag="XAI READY"
          />
        </section>
      </main>
    </div>
  );
};

const InfoItem = ({ icon, label, value }) => (
  <div className="flex items-center justify-between text-sm p-3 bg-slate-50 rounded-xl border border-slate-100">
    <div className="flex items-center gap-2 text-slate-500">
      {icon}
      <span>{label}</span>
    </div>
    <span className="font-bold text-slate-700">{value}</span>
  </div>
);

const MetricBox = ({ title, desc, tag }) => (
  <div className="flex flex-col gap-2">
    <div className="flex items-center justify-between">
      <span className="text-[10px] font-black text-clinical-500 uppercase tracking-widest">{tag}</span>
    </div>
    <h4 className="font-bold text-slate-800">{title}</h4>
    <p className="text-xs text-slate-500 leading-relaxed">{desc}</p>
  </div>
);

export default App;
