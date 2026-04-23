'use client';
import { useState, useRef, useEffect } from 'react';
import { Bell, Moon, ChevronDown, Check, Columns, Download } from 'lucide-react';
import { MODELS } from '@/lib/models';
import { Model } from '@/lib/types';

export default function TopBar({ 
  activeModel, 
  setActiveModel,
  onModelSwitch,
  isSplitView,
  onToggleSplit,
  onExport
}: { 
  activeModel: Model, 
  setActiveModel: (m: Model) => void,
  onModelSwitch?: (name: string) => void,
  isSplitView?: boolean,
  onToggleSplit?: () => void,
  onExport?: () => void
}) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSelect = (m: Model) => {
    setActiveModel(m);
    setIsOpen(false);
    if(onModelSwitch) onModelSwitch(m.name);
  };

  return (
    <div className="flex items-center justify-between p-4 border-b border-border h-[60px] shrink-0 bg-main z-10 relative">
      <div className="font-semibold text-lg flex items-center gap-[2px]">
        <span className="font-normal text-text-primary">Omni</span><span className="text-accent font-bold">AI</span>
      </div>

      <div className="relative" ref={dropdownRef}>
        <button 
          onClick={() => setIsOpen(!isOpen)}
          className="flex items-center gap-2 hover:bg-surface px-3 py-1.5 rounded-md transition-colors text-text-primary outline-none"
        >
          <div className="w-2 h-2 rounded-full" style={{ backgroundColor: activeModel.color }}></div>
          <span className="text-sm font-medium">{activeModel.name}</span>
          <ChevronDown size={14} className="text-text-secondary" />
        </button>

        {isOpen && (
          <div className="absolute top-full lg:left-1/2 lg:-translate-x-1/2 left-0 mt-1 w-64 bg-white border border-border rounded-lg shadow-lg z-50 overflow-hidden">
            {MODELS.map((m) => (
              <div 
                key={m.id} 
                onClick={() => handleSelect(m)}
                className="flex items-center gap-3 p-3 hover:bg-surface cursor-pointer text-sm"
              >
                <div className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: m.color }}></div>
                <span className={`font-medium ${activeModel.id === m.id ? 'text-text-primary' : 'text-text-primary'}`}>{m.name}</span>
                <span className="ml-auto text-text-muted text-xs truncate max-w-[80px]">{m.description}</span>
                {activeModel.id === m.id && <Check size={14} className="text-text-primary ml-1 shrink-0" />}
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="flex items-center gap-4 text-text-secondary">
        <button className="outline-none hover:text-text-primary transition-colors" title="Export Chat" onClick={onExport}>
           <Download size={18} />
        </button>
        <button 
           className={`outline-none transition-colors ${isSplitView ? 'text-accent' : 'hover:text-text-primary'}`} 
           title={isSplitView ? "Disable Split View" : "Enable Split View"}
           onClick={onToggleSplit}
        >
           <Columns size={18} />
        </button>
        <button className="outline-none hover:text-text-primary transition-colors pb-[1px]" title="Notifications">
           <Bell size={18} />
        </button>
      </div>
    </div>
  );
}
