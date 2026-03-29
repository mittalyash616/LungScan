import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, CheckCircle2, FileDown, Activity, RefreshCw, ShieldAlert, ListChecks, Stethoscope, Image as ImageIcon, Layers, ZoomIn, ZoomOut, Sun, Contrast, FileText } from 'lucide-react';
import api from '../services/api';

const staggerContainer = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.1 }
  }
};

const fadeUp = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 }
};

const Dashboard = ({ data, uploadedImage, onReset }) => {
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [zoom, setZoom] = useState(1);
  const [brightness, setBrightness] = useState(100);
  const [contrast, setContrast] = useState(100);
  const [clinicalNotes, setClinicalNotes] = useState("");
  const [pdfLoading, setPdfLoading] = useState(false);
  
  const isConfident = data.status === "CONFIDENT";
  const confidencePercent = (data.confidence * 100).toFixed(1);

  const handleGetReport = async () => {
    setPdfLoading(true);
    try {
      const payload = {
        disease: data.disease,
        confidence: data.confidence,
        status: data.status,
        heatmap_path: data.heatmap,
        explanation: data.explanation,
        symptoms: data.symptoms,
        precautions: data.precautions,
        next_steps: data.next_steps,
        disclaimer: data.disclaimer,
        clinical_notes: clinicalNotes
      };
      const res = await api.post('/report/custom', payload);
      const url = api.defaults.baseURL + res.data.report_url;
      window.open(url, '_blank');
    } catch (err) {
      console.error("Failed to generate custom report", err);
      window.open(api.defaults.baseURL + data.report, '_blank');
    } finally {
      setPdfLoading(false);
    }
  };

  return (
    <motion.div 
      variants={staggerContainer}
      initial="hidden"
      animate="show"
      className="space-y-8 diagnostic-card"
    >
      {/* Header Section */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <motion.div variants={fadeUp}>
          <h2 className="text-xl lg:text-3xl font-black text-gray-900 dark:text-white tracking-tight flex items-center gap-3">
            <Activity className="w-5 h-5 lg:w-8 lg:h-8 text-medical-blue" />
            Diagnostic Analysis
          </h2>
          <p className="text-[11px] lg:text-sm text-gray-500 dark:text-gray-400 font-medium mt-1">Real-time neural network inference results</p>
        </motion.div>
        
        <motion.button
          variants={fadeUp}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={onReset}
          className="flex items-center justify-center gap-2 px-5 py-2.5 bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-200 rounded-xl border border-gray-200 dark:border-gray-700 shadow-sm hover:border-medical-blue transition-colors font-bold text-sm no-print"
        >
          <RefreshCw className="w-4 h-4" />
          New Analysis
        </motion.button>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 lg:gap-8 items-start">
        {/* Left Column: Image & Visualization */}
        <motion.div variants={fadeUp} className="xl:col-span-6 space-y-6">
          <div className="bg-white dark:bg-gray-900 rounded-[1.5rem] lg:rounded-[2.5rem] p-3 lg:p-4 border border-gray-200/50 dark:border-gray-800/50 shadow-2xl relative overflow-hidden group">
            {/* Image Toolbar */}
            <div className="absolute top-6 lg:top-8 left-1/2 -translate-x-1/2 z-20 flex items-center gap-2 px-4 py-2 bg-black/60 backdrop-blur-md rounded-2xl border border-white/10 opacity-0 group-hover:opacity-100 transition-opacity duration-300 no-print">
              <button 
                onClick={() => setZoom(z => Math.max(0.5, z - 0.1))}
                className="p-1.5 text-white/70 hover:text-white transition-colors"
                title="Zoom Out"
              ><ZoomOut className="w-4 h-4" /></button>
              <div className="w-px h-4 bg-white/10 mx-1" />
              <button 
                onClick={() => setZoom(z => Math.min(3, z + 0.1))}
                className="p-1.5 text-white/70 hover:text-white transition-colors"
                title="Zoom In"
              ><ZoomIn className="w-4 h-4" /></button>
            </div>

            {/* Main Image Container */}
            <div className="relative rounded-2xl lg:rounded-[2rem] overflow-hidden bg-gray-950 flex items-center justify-center aspect-square max-h-[600px] w-full shadow-inner">
              <motion.img 
                animate={{ 
                  scale: zoom,
                  filter: `brightness(${brightness}%) contrast(${contrast}%)` 
                }}
                transition={{ type: "spring", stiffness: 300, damping: 30 }}
                src={showHeatmap && data.heatmap ? (data.heatmap.startsWith('http') ? data.heatmap : `${api.defaults.baseURL}${data.heatmap}`) : uploadedImage} 
                className="w-full h-full object-contain transition-all duration-700 ease-out h-full w-full"
                alt="Radiology View"
              />
              
              {/* Interaction Overlay */}
              <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent pointer-events-none" />
              
              <div className="absolute bottom-4 lg:bottom-6 left-4 lg:left-6 right-4 lg:right-6 flex items-end justify-between pointer-events-none">
                <div className="bg-black/40 backdrop-blur-md px-3 lg:px-4 py-2 rounded-xl border border-white/10 pointer-events-auto">
                  <p className="text-[9px] lg:text-[10px] text-white/50 uppercase font-black tracking-widest mb-1">Mode</p>
                  <div className="flex gap-1 bg-white/5 p-1 rounded-lg">
                    <button 
                      onClick={() => setShowHeatmap(false)}
                      className={`px-2 lg:px-3 py-1 rounded-md text-[10px] lg:text-[11px] font-bold transition-all ${!showHeatmap ? 'bg-medical-blue text-white' : 'text-white/60 hover:text-white'}`}
                    >Original</button>
                    {data.heatmap && (
                      <button 
                        onClick={() => setShowHeatmap(true)}
                        className={`px-2 lg:px-3 py-1 rounded-md text-[10px] lg:text-[11px] font-bold transition-all ${showHeatmap ? 'bg-medical-blue text-white' : 'text-white/60 hover:text-white'}`}
                      >Heatmap</button>
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* Image Tuning Controls */}
            <div className="mt-6 px-2 lg:px-4 pb-4 grid grid-cols-1 sm:grid-cols-2 gap-6 lg:gap-8 border-t border-gray-100 dark:border-gray-800 pt-6">
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <label className="text-[10px] lg:text-[11px] font-black text-gray-500 uppercase tracking-widest flex items-center gap-2">
                    <Sun className="w-3 h-3" /> Brightness
                  </label>
                  <span className="text-xs font-bold text-medical-blue">{brightness}%</span>
                </div>
                <input 
                  type="range" min="50" max="150" value={brightness} 
                  onChange={(e) => setBrightness(parseInt(e.target.value))}
                  className="w-full h-1.5 bg-gray-100 dark:bg-gray-800 rounded-lg appearance-none cursor-pointer accent-medical-blue" 
                />
              </div>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <label className="text-[10px] lg:text-[11px] font-black text-gray-500 uppercase tracking-widest flex items-center gap-2">
                    <Contrast className="w-3 h-3" /> Contrast
                  </label>
                  <span className="text-xs font-bold text-medical-blue">{contrast}%</span>
                </div>
                <input 
                  type="range" min="50" max="150" value={contrast} 
                  onChange={(e) => setContrast(parseInt(e.target.value))}
                  className="w-full h-1.5 bg-gray-100 dark:bg-gray-800 rounded-lg appearance-none cursor-pointer accent-medical-blue no-print" 
                />
              </div>
            </div>
          </div>
        </motion.div>

        {/* Right Column: Insights & Breakdown */}
        <motion.div variants={fadeUp} className="xl:col-span-6 space-y-6">
          <div className="bg-white dark:bg-gray-900 rounded-2xl lg:rounded-[2.5rem] p-5 lg:p-8 border border-gray-200/50 dark:border-gray-800/50 shadow-xl relative overflow-hidden flex flex-col min-h-[400px] lg:min-h-[500px]">
            {/* Confidence Ring Background */}
            <div className="absolute -top-20 -right-20 w-64 h-64 bg-medical-blue/5 blur-[100px] rounded-full pointer-events-none" />

            {/* Prediction Card */}
            <div className="relative z-10 flex flex-col sm:flex-row items-start justify-between mb-8 gap-6">
              <div className="space-y-1">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`px-2.5 py-1 rounded-lg text-[10px] font-black uppercase tracking-widest ${isConfident ? 'bg-emerald-500/10 text-emerald-600' : 'bg-amber-500/10 text-amber-600'}`}>
                    {data.status} Result
                  </span>
                </div>
                <h3 className="text-2xl lg:text-4xl font-black text-gray-900 dark:text-white leading-tight">
                  {data.disease}
                </h3>
              </div>
              
              <div className="text-right self-end sm:self-start">
                <div className="relative inline-flex items-center justify-center p-1 bg-gray-50 dark:bg-gray-800 rounded-full border border-gray-100 dark:border-gray-700">
                  <svg className="w-16 h-16 lg:w-20 lg:h-20 transform -rotate-90">
                    <circle cx="32" cy="32" r="28" stroke="currentColor" strokeWidth="6" fill="transparent" className="text-gray-200 dark:text-gray-700 lg:hidden" />
                    <circle cx="40" cy="40" r="34" stroke="currentColor" strokeWidth="8" fill="transparent" className="text-gray-200 dark:text-gray-700 hidden lg:block" />
                    
                    <circle 
                      cx="32" cy="32" r="28" stroke="currentColor" strokeWidth="6" fill="transparent"
                      strokeDasharray={175.9} strokeDashoffset={175.9 * (1 - data.confidence)}
                      className="text-medical-blue transition-all duration-1000 ease-out lg:hidden"
                    />
                    <circle 
                      cx="40" cy="40" r="34" stroke="currentColor" strokeWidth="8" fill="transparent"
                      strokeDasharray={213.6} strokeDashoffset={213.6 * (1 - data.confidence)}
                      className="text-medical-blue transition-all duration-1000 ease-out hidden lg:block"
                    />
                  </svg>
                  <div className="absolute flex flex-col items-center">
                    <span className="text-sm lg:text-lg font-black text-medical-blue">{confidencePercent}%</span>
                  </div>
                </div>
                <p className="text-[9px] font-black text-gray-400 uppercase tracking-widest mt-2">Confidence</p>
              </div>
            </div>

            {/* AI Reasoning */}
            <div className="relative z-10 flex-grow space-y-6">
              <motion.div variants={fadeUp} className="p-4 lg:p-5 bg-blue-50/50 dark:bg-medical-blue/5 rounded-2xl lg:rounded-3xl border border-medical-blue/10">
                <h4 className="text-sm lg:text-[15px] font-bold text-gray-900 dark:text-white mb-3 flex items-center gap-2 tracking-wide uppercase">
                  <div className="p-1.5 bg-medical-blue/20 rounded-lg"><Layers className="w-4 h-4 text-medical-blue" /></div>
                  Pathological Insight
                </h4>
                <p className="text-xs lg:text-sm text-gray-600 dark:text-gray-300 leading-relaxed font-medium italic">
                  "{data.explanation}"
                </p>
              </motion.div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <motion.div variants={fadeUp} className="p-4 lg:p-5 bg-gray-50 dark:bg-gray-800/40 rounded-2xl lg:rounded-3xl border border-gray-100 dark:border-gray-800/80">
                  <h4 className="text-[10px] lg:text-[11px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4 flex items-center gap-2">
                    <ListChecks className="w-4 h-4" /> Symptoms
                  </h4>
                  <ul className="space-y-3">
                    {(data.symptoms || []).map((s, i) => (
                      <motion.li 
                        key={i}
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="flex items-center gap-2 text-[11px] lg:text-xs font-bold text-gray-700 dark:text-gray-200"
                      >
                        <div className="w-1.5 h-1.5 rounded-full bg-medical-blue flex-shrink-0" />
                        {s}
                      </motion.li>
                    ))}
                  </ul>
                </motion.div>
                
                <motion.div variants={fadeUp} className="p-4 lg:p-5 bg-gray-50 dark:bg-gray-800/40 rounded-2xl lg:rounded-3xl border border-gray-100 dark:border-gray-800/80">
                  <h4 className="text-[10px] lg:text-[11px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4 flex items-center gap-2">
                    <ShieldAlert className="w-4 h-4" /> Precautions
                  </h4>
                  <ul className="space-y-3">
                    {(data.precautions || []).map((p, i) => (
                      <motion.li 
                        key={i}
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        className="flex items-center gap-2 text-[11px] lg:text-xs font-bold text-gray-700 dark:text-gray-200"
                      >
                        <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 flex-shrink-0" />
                        {p}
                      </motion.li>
                    ))}
                  </ul>
                </motion.div>
              </div>
            </div>

            {/* Doctor's Clinical Notes Section */}
            <motion.div variants={fadeUp} className="mt-8 pt-6 border-t border-gray-100 dark:border-gray-800/80">
              <h4 className="text-sm lg:text-[15px] font-bold text-gray-900 dark:text-white mb-3 flex items-center gap-2 tracking-wide uppercase">
                <div className="p-1.5 bg-indigo-500/10 rounded-lg"><FileText className="w-4 h-4 text-indigo-500" /></div>
                Clinical Notes
              </h4>
              <textarea
                value={clinicalNotes}
                onChange={(e) => setClinicalNotes(e.target.value)}
                placeholder="Type clinician observations here..."
                className="w-full h-24 lg:h-32 bg-gray-50 dark:bg-gray-800/40 border border-gray-200 dark:border-gray-700 rounded-xl p-4 text-sm text-gray-800 dark:text-gray-200 focus:outline-none focus:ring-2 focus:ring-medical-blue focus:border-transparent transition-all resize-none font-medium custom-scrollbar"
              />
            </motion.div>

            {/* Actions */}
            <div className="flex flex-col sm:flex-row gap-4 relative z-10 mt-8 no-print">
              {data.report && (
                <motion.button 
                  whileHover={{ scale: 1.02, y: -2 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={handleGetReport}
                  disabled={pdfLoading}
                  className="flex-1 flex items-center justify-center gap-2 py-4 px-4 bg-medical-blue hover:bg-blue-700 text-white rounded-xl lg:rounded-2xl shadow-lg shadow-medical-blue/25 transition-colors text-sm lg:text-[15px] font-bold disabled:opacity-50"
                >
                  {pdfLoading ? <Activity className="w-5 h-5 animate-spin" /> : <FileDown className="w-5 h-5" />}
                  {pdfLoading ? "Generating..." : "PDF Report"}
                </motion.button>
              )}
              <motion.button 
                whileHover={{ scale: 1.02, y: -2 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => window.print()}
                className="flex-1 flex items-center justify-center gap-2 py-4 px-4 bg-gray-900 dark:bg-white text-white dark:text-gray-900 rounded-xl lg:rounded-2xl shadow-lg transition-colors text-sm lg:text-[15px] font-bold"
              >
                <Stethoscope className="w-5 h-5" />
                Print
              </motion.button>
            </div>
          </div>

          <div className="mt-8 pt-5 border-t border-gray-200/50 dark:border-gray-800/50 text-center relative z-10 bg-gray-50/50 dark:bg-gray-800/20 -mx-6 lg:-mx-8 -mb-6 lg:-mb-8 p-6 rounded-b-[1.5rem] lg:rounded-b-[2rem]">
            <p className="text-[9px] lg:text-[10px] text-gray-400 font-bold uppercase tracking-widest">{data.disclaimer}</p>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default Dashboard;
