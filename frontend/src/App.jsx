import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Activity, BarChart3, Microscope, Settings, ShieldCheck, LogOut, ChevronRight, User } from 'lucide-react';
import UploadSection from './components/UploadSection';
import Dashboard from './components/Dashboard';
import HistoryPanel from './components/HistoryPanel';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import api from './services/api';
import authService from './services/authService';
import LoginPage from './components/LoginPage';

const App = () => {
  const [user, setUser] = useState(authService.getCurrentUser());
  const [isAuthenticated, setIsAuthenticated] = useState(authService.isAuthenticated());
  const [prediction, setPrediction] = useState(null);
  const [uploadedImage, setUploadedImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [history, setHistory] = useState([]);
  const [activeTab, setActiveTab] = useState('scanner'); 
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  const fetchHistory = async () => {
    if (!isAuthenticated) return;
    try {
      const res = await api.get('/history');
      // Backend now returns the array directly or in a wrap depending on recent edits
      setHistory(Array.isArray(res.data) ? res.data : res.data.history || []);
    } catch (err) {
      console.error("Failed to fetch history", err);
      if (err.response?.status === 401) {
        handleLogout();
      }
    }
  };

  useEffect(() => {
    if (isAuthenticated) {
      fetchHistory();
    }
  }, [isAuthenticated]);

  const handleLoginSuccess = () => {
    setUser(authService.getCurrentUser());
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    authService.logout();
    setUser(null);
    setIsAuthenticated(false);
  };

  const handleUploadSuccess = (data, imageUrl) => {
    setUploadedImage(imageUrl);
    setPrediction(data);
    fetchHistory();
    setActiveTab('scanner');
  };

  const navItems = [
    { id: 'scanner', label: 'Diagnostic Scanner', icon: Activity },
    { id: 'analytics', label: 'Global Analytics', icon: BarChart3 },
    { id: 'history', label: 'Patient Records', icon: ShieldCheck },
  ];

  const renderActivePage = () => {
    switch (activeTab) {
      case 'scanner':
        return (
          <motion.div 
            key="scanner"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -15 }}
            transition={{ duration: 0.3 }}
            className="max-w-7xl mx-auto w-full grid grid-cols-1 xl:grid-cols-12 gap-4 lg:gap-8"
          >
            <div className="xl:col-span-9 space-y-4 lg:space-y-8">
              {!prediction ? (
                <UploadSection onUploadSuccess={handleUploadSuccess} />
              ) : (
                <Dashboard 
                  data={prediction} 
                  uploadedImage={uploadedImage}
                  onReset={() => { setPrediction(null); setUploadedImage(null); }} 
                />
              )}
            </div>
            <div className="xl:col-span-3 space-y-8">
              <div className="sticky top-8">
                <HistoryPanel history={history} onSelect={setPrediction} />
              </div>
            </div>
          </motion.div>
        );
      case 'analytics':
        return (
          <motion.div 
            key="analytics"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -15 }}
            transition={{ duration: 0.3 }}
            className="max-w-7xl mx-auto w-full"
          >
            <AnalyticsDashboard />
          </motion.div>
        );
      case 'history':
        return (
          <motion.div 
            key="history"
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -15 }}
            transition={{ duration: 0.3 }}
            className="max-w-7xl mx-auto w-full"
          >
            <div className="bg-white dark:bg-gray-900 rounded-[1.5rem] lg:rounded-[2.5rem] p-6 lg:p-10 border border-gray-100 dark:border-gray-800 shadow-xl">
              <div className="flex flex-col md:flex-row md:items-center justify-between mb-10 gap-4">
                <div>
                  <h2 className="text-2xl lg:text-3xl font-black text-gray-900 dark:text-white tracking-tight">Patient Audit Logs</h2>
                  <p className="text-sm text-gray-500 dark:text-gray-400 font-medium">Complete clinical history and diagnostic archives.</p>
                </div>
                <div className="flex shrink-0">
                   <div className="px-4 py-2 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700 text-[10px] font-black text-gray-500 uppercase tracking-widest">
                     {history.length} Total Records
                   </div>
                </div>
              </div>
              
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                {history.length === 0 ? (
                  <div className="col-span-full py-20 text-center opacity-30">
                    <ShieldCheck className="w-16 h-16 mx-auto mb-4" />
                    <p className="font-black uppercase tracking-widest">No patient data found</p>
                  </div>
                ) : (
                  history.map((record, idx) => (
                    <motion.div 
                      key={record.id || idx}
                      whileHover={{ y: -5 }}
                      onClick={() => { setPrediction(record); setActiveTab('scanner'); }}
                      className="p-6 bg-gray-50/50 dark:bg-gray-800/40 border border-gray-100 dark:border-gray-800 rounded-3xl cursor-pointer hover:border-medical-blue hover:bg-white dark:hover:bg-gray-800 transition-all group"
                    >
                      <div className="flex items-center justify-between mb-4">
                        <div className={`px-2 py-1 rounded-lg text-[10px] font-black uppercase tracking-widest ${record.status === 'CONFIDENT' ? 'bg-emerald-500/10 text-emerald-600' : 'bg-amber-500/10 text-amber-600'}`}>
                          {record.status}
                        </div>
                        <span className="text-[10px] text-gray-400 font-bold">{record.timestamp.split(' ')[0]}</span>
                      </div>
                      <h4 className="text-lg font-black text-gray-900 dark:text-white mb-2 group-hover:text-medical-blue transition-colors truncate">{record.disease}</h4>
                      <div className="flex items-center gap-2 text-xs text-gray-500 font-bold uppercase tracking-widest">
                        <Activity className="w-3 h-3" />
                        Conf: {(parseFloat(record.confidence) * 100).toFixed(1)}%
                      </div>
                      <div className="mt-6 flex items-center justify-between text-medical-blue lg:opacity-0 lg:group-hover:opacity-100 transition-opacity">
                        <span className="text-xs font-black uppercase tracking-widest">Full Report</span>
                        <ChevronRight className="w-4 h-4" />
                      </div>
                    </motion.div>
                  ))
                )}
              </div>
            </div>
          </motion.div>
        );
      default:
        return null;
    }
  };

  if (!isAuthenticated) {
    return <LoginPage onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="flex h-screen bg-[#f8fafc] dark:bg-[#020617] overflow-hidden selection:bg-medical-blue/30 relative">
      
      {/* Background Decor */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none z-0">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-blue-400/10 blur-[120px] rounded-full" />
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] bg-indigo-500/10 blur-[120px] rounded-full" />
      </div>

      {/* Mobile Sidebar Overlay */}
      <AnimatePresence>
        {isSidebarOpen && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setIsSidebarOpen(false)}
            className="fixed inset-0 bg-black/40 backdrop-blur-sm z-40 lg:hidden"
          />
        )}
      </AnimatePresence>

      {/* Persistent / Responsive Left Sidebar */}
      <aside className={`no-print fixed lg:relative top-0 left-0 h-full w-72 bg-white/70 dark:bg-gray-950/70 backdrop-blur-2xl border-r border-gray-200/50 dark:border-gray-800/50 flex flex-col z-50 shadow-2xl transition-transform duration-300 transform ${isSidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
        {/* Brand & Logo */}
        <div className="p-8 pb-4">
          <div className="flex items-center gap-4 group cursor-pointer" onClick={() => { setActiveTab('scanner'); setIsSidebarOpen(false); }}>
            <div className="relative p-3 bg-gradient-to-br from-medical-blue to-blue-600 rounded-2xl shadow-lg shadow-medical-blue/30 group-hover:scale-105 transition-transform duration-300">
              <Microscope className="w-7 h-7 text-white" />
              <div className="absolute inset-0 bg-white/20 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity" />
            </div>
            <div>
              <h1 className="text-2xl font-black bg-clip-text text-transparent bg-gradient-to-r from-gray-900 to-gray-600 dark:from-white dark:to-gray-400 tracking-tight">
                LungScan 
                <span className="text-medical-blue ml-1 relative">
                  v2
                  <span className="absolute -bottom-1 left-0 w-full h-1 bg-medical-blue/20 rounded-full" />
                </span>
              </h1>
              <p className="text-[10px] uppercase tracking-[0.2em] font-black text-gray-400 dark:text-gray-500 mt-1">Diagnostic Suite</p>
            </div>
          </div>
        </div>

        {/* User Identity Profile */}
        <div className="px-6 py-4 mx-4 mt-4 bg-gray-50 dark:bg-gray-900/50 rounded-2xl border border-gray-100 dark:border-gray-800/80 hover:border-medical-blue/30 transition-colors cursor-pointer group flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-medical-blue/10 flex items-center justify-center text-medical-blue ring-2 ring-white dark:ring-gray-900 shadow-sm">
            <User className="w-5 h-5" />
          </div>
          <div className="flex-1 overflow-hidden">
            <p className="text-sm font-bold text-gray-900 dark:text-gray-100 group-hover:text-medical-blue transition-colors truncate">
              {user?.full_name || 'Dr. Yash Mittal'}
            </p>
            <p className="text-[11px] font-medium text-gray-500 truncate">{user?.email || 'Chief Pulmonologist'}</p>
          </div>
        </div>

        {/* Navigation Menu */}
        <nav className="flex-1 px-4 mt-8 space-y-2 overflow-y-auto custom-scrollbar">
          <p className="px-4 text-[10px] font-black text-gray-400 uppercase tracking-widest mb-4">Main Menu</p>
          
          {navItems.map((item) => {
            const isActive = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => { setActiveTab(item.id); setIsSidebarOpen(false); }}
                className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-xl font-bold transition-all duration-300 relative overflow-hidden ${
                  isActive 
                    ? 'text-medical-blue bg-medical-blue/10' 
                    : 'text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200 hover:bg-gray-50 dark:hover:bg-gray-900'
                }`}
              >
                {isActive && (
                  <motion.div 
                    layoutId="active-nav-indicator"
                    className="absolute left-0 top-0 bottom-0 w-1 bg-medical-blue rounded-r-full"
                    transition={{ type: "spring", stiffness: 300, damping: 30 }}
                  />
                )}
                <item.icon className="w-5 h-5 relative z-10" />
                <span className="relative z-10 text-[14px]">{item.label}</span>
              </button>
            )
          })}
        </nav>

        {/* Bottom Actions */}
        <div className="p-4 mt-auto space-y-2">
          <button className="w-full flex items-center gap-3 px-4 py-3 rounded-xl font-bold text-gray-500 hover:text-gray-900 dark:hover:text-gray-200 hover:bg-gray-50 dark:hover:bg-gray-900 transition-all text-[14px]">
            <Settings className="w-5 h-5" /> Settings
          </button>
          <button 
            onClick={handleLogout}
            className="w-full flex items-center justify-between px-4 py-3 rounded-xl font-bold text-red-500 hover:bg-red-50 dark:hover:bg-red-500/10 transition-all text-[14px]"
          >
            <div className="flex items-center gap-3"><LogOut className="w-5 h-5" /> Logout</div>
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col h-screen relative z-10 overflow-hidden">
        {/* Top App Bar inside main content */}
        <header className="no-print h-20 px-4 lg:px-8 flex items-center justify-between border-b border-gray-200/50 dark:border-gray-800/50 bg-white/40 dark:bg-gray-950/40 backdrop-blur-xl shrink-0">
          <div className="flex items-center gap-4">
            {/* Hamburger for mobile */}
            <button 
              onClick={() => setIsSidebarOpen(true)}
              className="lg:hidden p-2 text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
            >
              <Activity className="w-6 h-6" />
            </button>
            <div>
              <h2 className="text-lg lg:text-xl font-black text-gray-900 dark:text-white tracking-tight capitalize leading-tight">
                {navItems.find(i => i.id === activeTab)?.label || 'Workspace'}
              </h2>
              <p className="text-[10px] lg:text-xs text-gray-500 font-medium">
                {activeTab === 'scanner' ? 'Upload, scan, and generate reports.' : 
                 activeTab === 'analytics' ? 'Global metrics and platform usage.' :
                 'Archive of all clinical diagnoses.'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4">
             <div className="hidden sm:flex px-4 py-2 bg-emerald-500/10 rounded-full border border-emerald-500/20 items-center gap-2">
              <div className="w-2.5 h-2.5 bg-emerald-500 rounded-full animate-pulse shadow-[0_0_10px_rgba(16,185,129,0.5)]" />
              <span className="text-[10px] lg:text-[11px] font-black text-emerald-600 dark:text-emerald-400 uppercase tracking-widest shrink-0">Neural Net Online</span>
            </div>
          </div>
        </header>

        {/* Scrollable Page Content */}
        <div className="flex-1 overflow-y-auto px-3 sm:px-4 lg:px-8 py-4 sm:py-6 lg:py-8 custom-scrollbar relative">
          <AnimatePresence mode="wait">
            {renderActivePage()}
          </AnimatePresence>
        </div>
      </main>

    </div>
  );
};

export default App;
