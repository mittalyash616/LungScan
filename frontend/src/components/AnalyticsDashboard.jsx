import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { TrendingUp, Users, Activity, ListChecks, Loader2, Database, ShieldAlert } from 'lucide-react';
import api from '../services/api';

const COLORS = ['#0ea5e9', '#6366f1', '#f59e0b', '#ef4444', '#10b981'];

const containerVariants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.1 }
  }
};

const itemVariants = {
  hidden: { opacity: 0, scale: 0.95, y: 10 },
  show: { opacity: 1, scale: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
};

const MetricCard = ({ icon: Icon, title, value, subtitle, trend }) => (
  <motion.div variants={itemVariants} className="bg-white dark:bg-gray-900 p-5 lg:p-6 rounded-[1.5rem] lg:rounded-[2rem] border border-gray-100 dark:border-gray-800 shadow-xl shadow-gray-200/20 dark:shadow-none relative overflow-hidden group">
    <div className="absolute -right-10 -top-10 w-32 h-32 bg-medical-blue/5 rounded-full blur-[40px] group-hover:bg-medical-blue/10 transition-colors" />
    <div className="flex justify-between items-start mb-4 relative z-10">
      <div className="p-2.5 lg:p-3 bg-gray-50 dark:bg-gray-800/80 rounded-2xl ring-1 ring-gray-100 dark:ring-gray-700">
        <Icon className="w-5 lg:w-6 h-5 lg:h-6 text-medical-blue" />
      </div>
      {trend && (
        <span className="text-[9px] lg:text-[10px] font-bold text-emerald-500 bg-emerald-500/10 px-2 py-1 rounded-full">{trend}</span>
      )}
    </div>
    <div className="relative z-10">
      <h3 className="text-[9px] lg:text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">{title}</h3>
      <div className="flex items-baseline gap-2">
        <span className="text-2xl lg:text-3xl font-black text-gray-900 dark:text-white tracking-tight">{value}</span>
        <span className="text-[10px] lg:text-xs font-bold text-gray-400">{subtitle}</span>
      </div>
    </div>
  </motion.div>
);

const AnalyticsDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await api.get('/analytics');
        setData(res.data);
      } catch (err) {
        console.error("Failed to fetch analytics", err);
        setError(true);
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center text-gray-400">
        <Loader2 className="w-12 h-12 animate-spin mb-6 text-medical-blue" />
        <p className="text-xs font-black uppercase tracking-[0.2em]">Aggregating Global Network Data</p>
      </div>
    );
  }

  if (error || !data || data.total_scans === 0) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center text-center">
        <div className="w-24 h-24 bg-gray-50 dark:bg-gray-800/50 rounded-full flex items-center justify-center mb-6 border border-gray-100 dark:border-gray-700">
          <Database className="w-10 h-10 text-gray-300 dark:text-gray-600" />
        </div>
        <h3 className="text-2xl font-black text-gray-900 dark:text-white mb-2">Awaiting Telemetry</h3>
        <p className="text-gray-500 dark:text-gray-400 font-medium max-w-sm">
          Analytics require active records. Please upload scanning data to populate the dashboard.
        </p>
      </div>
    );
  }

  // Calculate reliability percentage safely
  const total = data.total_scans;
  const confident = data.confident || 0;
  const uncertain = data.uncertain || 0;
  const reliability = ((confident / total) * 100).toFixed(0);

  // Format chart data
  const frequencyData = Object.entries(data.disease_distribution).map(([disease, count]) => ({ disease, count }));
  const confidenceData = [
    { name: 'CONFIDENT', value: confident },
    { name: 'UNCERTAIN', value: uncertain }
  ];

  return (
    <motion.div 
      variants={containerVariants}
      initial="hidden"
      animate="show"
      className="space-y-6 lg:space-y-8 pb-10"
    >
      {/* High-level Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 lg:gap-6">
        <MetricCard 
          icon={Database} 
          title="Total Processed" 
          value={data.total_scans} 
          subtitle="scans"
          trend="Live" 
        />
        <MetricCard 
          icon={Activity} 
          title="Avg Neural Confidence" 
          value="High" 
          subtitle="status" 
        />
        <MetricCard 
          icon={ShieldAlert} 
          title="System Reliability" 
          value={`${reliability}%`} 
          subtitle="confident" 
        />
        <MetricCard 
          icon={ListChecks} 
          title="Diagnoses Tracked" 
          value={Object.keys(data.disease_distribution).length} 
          subtitle="active classes" 
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Main Chart: Frequency */}
        <motion.div variants={itemVariants} className="lg:col-span-8 bg-white dark:bg-gray-900 p-5 lg:p-8 rounded-[1.5rem] lg:rounded-[2.5rem] border border-gray-100 dark:border-gray-800 shadow-xl shadow-gray-200/20 dark:shadow-none min-h-[400px] lg:min-h-[450px] flex flex-col">
          <div className="mb-6 lg:mb-8">
            <h3 className="text-lg lg:text-xl font-black text-gray-900 dark:text-white tracking-tight flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-medical-blue" /> Detection Frequency
            </h3>
            <p className="text-[11px] lg:text-xs text-gray-500 font-medium mt-1">Cross-sectional analysis of identified pathologies.</p>
          </div>
          <div className="flex-1 bg-gray-50/50 dark:bg-gray-800/20 rounded-2xl lg:rounded-3xl p-3 lg:p-6 border border-gray-100 dark:border-gray-800/50">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={frequencyData} margin={{ top: 10, right: 10, left: -25, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" strokeOpacity={0.4} />
                <XAxis dataKey="disease" axisLine={false} tickLine={false} tick={{ fontSize: 9, fontWeight: 900, fill: '#64748b' }} dy={10} />
                <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 9, fontWeight: 900, fill: '#64748b' }} dx={-5} />
                <Tooltip 
                  cursor={{ fill: '#0ea5e9', opacity: 0.05 }}
                  contentStyle={{ borderRadius: '12px', border: '1px solid rgba(255,255,255,0.1)', boxShadow: '0 20px 25px -5px rgb(0 0 0 / 0.1)', background: 'rgba(15, 23, 42, 0.95)', backdropFilter: 'blur(10px)', color: '#fff', fontSize: '11px' }}
                  itemStyle={{ fontWeight: 800, color: '#0ea5e9' }}
                />
                <Bar dataKey="count" fill="url(#colorUv)" radius={[8, 8, 0, 0]} barSize={35} />
                <defs>
                  <linearGradient id="colorUv" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#0ea5e9" stopOpacity={1}/>
                    <stop offset="100%" stopColor="#6366f1" stopOpacity={0.8}/>
                  </linearGradient>
                </defs>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Secondary Detail: Reliability Breakdown */}
        <motion.div variants={itemVariants} className="lg:col-span-4 bg-white dark:bg-gray-900 p-5 lg:p-8 rounded-[1.5rem] lg:rounded-[2.5rem] border border-gray-100 dark:border-gray-800 shadow-xl shadow-gray-200/20 dark:shadow-none flex flex-col min-h-[400px] lg:min-h-[450px]">
          <div className="mb-6">
            <h3 className="text-lg lg:text-xl font-black text-gray-900 dark:text-white tracking-tight flex items-center gap-2">
              <Users className="w-5 h-5 text-indigo-500" /> Confidence Split
            </h3>
            <p className="text-[11px] lg:text-xs text-gray-500 font-medium mt-1">Network certainty distribution.</p>
          </div>
          
          <div className="flex-1 relative flex items-center justify-center -mt-4">
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={confidenceData}
                  innerRadius={55}
                  outerRadius={75}
                  paddingAngle={8}
                  dataKey="value"
                  stroke="none"
                  cornerRadius={8}
                >
                  {COLORS.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ borderRadius: '12px', border: 'none', background: '#0f172a', fontWeight: 'bold', fontSize: '11px' }} 
                  itemStyle={{ color: '#fff' }} 
                />
              </PieChart>
            </ResponsiveContainer>
            
            {/* Center Text */}
            <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
              <span className="text-2xl lg:text-3xl font-black text-gray-900 dark:text-white">{reliability}%</span>
              <span className="text-[8px] lg:text-[9px] font-black uppercase tracking-widest text-gray-400">Reliable</span>
            </div>
          </div>

          <div className="mt-auto space-y-3 bg-gray-50 dark:bg-gray-800/30 p-4 lg:p-5 rounded-2xl lg:rounded-3xl border border-gray-100 dark:border-gray-800/50">
             {confidenceData.map((item, i) => (
               <div key={item.name} className="flex items-center justify-between">
                 <div className="flex items-center gap-3">
                   <div className="w-2 rounded-full h-2 shadow-sm" style={{ backgroundColor: COLORS[i] }} />
                   <span className="text-[10px] lg:text-[11px] font-bold text-gray-500 dark:text-gray-400 uppercase tracking-widest">{item.name === "CONFIDENT" ? "High Target" : "Review Needed"}</span>
                 </div>
                 <span className="text-xs lg:text-sm font-black text-gray-900 dark:text-white">{item.value}</span>
               </div>
             ))}
          </div>
        </motion.div>
      </div>

    </motion.div>
  );
};

export default AnalyticsDashboard;
