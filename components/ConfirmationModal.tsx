'use client';
import { X, AlertTriangle } from 'lucide-react';

export default function ConfirmationModal({ 
  title, 
  message, 
  onConfirm, 
  onCancel,
  confirmText = "Confirm",
  confirmColor = "bg-[#D4537E]" // Default danger color
}: { 
  title: string;
  message: string;
  onConfirm: () => void;
  onCancel: () => void;
  confirmText?: string;
  confirmColor?: string;
}) {
  return (
    <div className="fixed inset-0 z-[100] bg-black/40 backdrop-blur-sm flex items-center justify-center p-4">
      <div 
        className="bg-white rounded-2xl shadow-2xl w-full max-w-sm overflow-hidden animate-in fade-in zoom-in-95 duration-200"
        onClick={e => e.stopPropagation()}
      >
        <div className="px-6 py-5 flex items-start gap-4">
          <div className="shrink-0 w-10 h-10 rounded-full bg-red-100 flex items-center justify-center text-red-600">
            <AlertTriangle size={20} />
          </div>
          <div className="flex-1">
            <h3 className="text-lg font-bold text-text-primary mb-1">{title}</h3>
            <p className="text-sm text-text-secondary leading-relaxed">{message}</p>
          </div>
        </div>
        
        <div className="bg-rail/30 px-6 py-4 flex gap-3 justify-end border-t border-border">
          <button 
            onClick={onCancel}
            className="px-4 py-2 text-sm font-semibold text-text-secondary hover:bg-white rounded-lg transition-colors border border-transparent hover:border-border"
          >
            Cancel
          </button>
          <button 
            onClick={onConfirm}
            className={`px-4 py-2 text-sm font-semibold text-white rounded-lg shadow-sm hover:opacity-90 transition-all ${confirmColor}`}
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}
