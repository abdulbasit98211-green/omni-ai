'use client';
import { ToastItem } from '@/lib/types';
import { CheckCircle2 } from 'lucide-react';

export default function ToastContainer({ toasts }: { toasts: ToastItem[] }) {
  if (toasts.length === 0) return null;

  return (
    <div className="fixed bottom-6 right-6 z-[100] flex flex-col gap-2.5 pointer-events-none">

      {toasts.map(t => (
        <div 
          key={t.id} 
          className="bg-text-primary text-white text-[13px] font-medium px-4 py-3 rounded-lg shadow-[0_4px_12px_rgba(0,0,0,0.15)] flex items-center gap-2.5 pointer-events-auto transform transition-all duration-300 translate-y-0 opacity-100"
        >
          <CheckCircle2 size={16} className="text-accent-light opacity-90" />
          {t.message}
        </div>
      ))}
    </div>
  );
}
