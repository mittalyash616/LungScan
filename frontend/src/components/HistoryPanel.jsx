import React from 'react';
import { motion } from 'framer-motion';
import { History, ShieldCheck, AlertTriangle, ChevronRight, Activity } from 'lucide-react';

const HistoryPanel = ({ history, onSelect }) => {
  return (
    <div className="bg-white dark:bg-gray-900 rounded-2xl lg:rounded-[2.5rem] p-5 lg:p-8 border border-gray-200 dark:border-gray-800 shadow-xl overflow-hidden min-h-[300px] lg:min-h-[600px] flex flex-col">
      <div className="flex items-center justify-between mb-8">
        <h3 className="text-xl font-black text-gray-900 dark:text-white tracking-tight flex items-center gap-2">
          <History className="w-5 h-5 text-medical-blue" />
          Audit Log
        </h3>
        <span className="text-[10px] bg-gray-100 dark:bg-gray-800 px-3 py-1 rounded-full font-black text-gray-400 uppercase tracking-widest">
          {history.length} Saved
        </span>
      </div>

      <div className="space-y-4 overflow-y-auto pr-2 custom-scrollbar flex-grow">
        {history.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center opacity-30 mt-20">
            <Activity className="w-12 h-12 mb-4" />
            <p className="text-xs uppercase font-black tracking-widest">History is Empty</p>
          </div>
        ) : (
          history.map((item, index) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: index * 0.05 }}
              onClick={() => onSelect(item)}
              className="group p-4 bg-gray-50/50 dark:bg-gray-800/40 border border-gray-100 dark:border-gray-800 rounded-2xl cursor-pointer hover:border-medical-blue hover:bg-medical-blue/5 transition-all relative overflow-hidden"
            >
              <div className="absolute top-0 right-0 w-16 h-16 bg-medical-blue/5 rounded-full blur-2xl group-hover:bg-medical-blue/10 transition-colors" />
              
              <div className="flex items-center gap-4 relative z-10">
                <div className="w-12 h-12 rounded-xl bg-white dark:bg-gray-700 shadow-sm border border-gray-100 dark:border-gray-600 flex-shrink-0 overflow-hidden">
                   {/* We might not have small thumbnails for history, but if we did, they'd go here */}
                   <div className="w-full h-full flex items-center justify-center opacity-20">
                     <Activity className="w-4 h-4 text-medical-blue" />
                   </div>
                </div>
                
                <div className="flex-grow min-w-0">
                  <h4 className="text-sm font-black text-gray-900 dark:text-white truncate tracking-tight">{item.disease}</h4>
                  <div className="flex items-center gap-2 mt-1">
                    <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded ${item.status === 'CONFIDENT' ? 'bg-emerald-500/10 text-emerald-600' : 'bg-amber-500/10 text-amber-600'}`}>
                      {item.status}
                    </span>
                    <span className="text-[10px] text-gray-400 font-bold uppercase tracking-widest">{item.timestamp.split('T')[0]}</span>
                  </div>
                </div>
                
                <ChevronRight className="w-4 h-4 text-gray-300 group-hover:text-medical-blue group-hover:translate-x-1 transition-all" />
              </div>
            </motion.div>
          ))
        )}
      </div>

      <div className="mt-8 p-4 bg-blue-50/30 dark:bg-medical-blue/5 rounded-3xl border border-medical-blue/10">
        <p className="text-[10px] font-bold text-medical-blue uppercase tracking-[0.2em] mb-1">Clinician Access</p>
        <p className="text-[11px] text-gray-500 dark:text-gray-400 font-medium italic">
          Audit logs are permanently synced to local persistence for compliance.
        </p>
      </div>
    </div>
  );
};

export default HistoryPanel;
