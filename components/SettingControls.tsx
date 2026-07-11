'use client';
import { ReactNode } from 'react';
import { ChevronDown } from 'lucide-react';

// --- Card Container ---
export function SettingsCard({ children, title, description }: { children: ReactNode, title?: string, description?: string }) {
  return (
    <div className="bg-white border border-border rounded-2xl overflow-hidden shadow-sm mb-4">
      {(title || description) && (
        <div className="px-6 py-4 border-b border-border bg-rail/30">
          {title && <h3 className="text-sm font-bold text-text-primary uppercase tracking-wider">{title}</h3>}
          {description && <p className="text-xs text-text-muted mt-1">{description}</p>}
        </div>
      )}
      <div className="p-0 divide-y divide-border">
        {children}
      </div>
    </div>
  );
}

// --- Row Component ---
export function SettingRow({ label, description, children, icon: Icon }: { label: string, description?: string, children: ReactNode, icon?: any }) {
  return (
    <div className="px-6 py-5 flex items-start justify-between gap-8 hover:bg-rail/10 transition-colors">
      <div className="flex gap-3">
        {Icon && <Icon size={18} className="text-text-muted mt-0.5 shrink-0" />}
        <div className="flex flex-col gap-1">
          <label className="text-[14px] font-semibold text-text-primary leading-none">{label}</label>
          {description && <p className="text-[12px] text-text-muted leading-relaxed max-w-sm">{description}</p>}
        </div>
      </div>
      <div className="shrink-0 flex items-center">
        {children}
      </div>
    </div>
  );
}

// --- Toggle Switch ---
export function Toggle({ enabled, onChange }: { enabled: boolean, onChange: (val: boolean) => void }) {
  return (
    <button
      role="switch"
      aria-checked={enabled}
      onClick={() => onChange(!enabled)}
      className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${enabled ? 'bg-accent' : 'bg-border'}`}
    >
      <span
        className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${enabled ? 'translate-x-5' : 'translate-x-0'}`}
      />
    </button>
  );
}

// --- Segmented Control ---
export function SegmentedControl({ options, value, onChange }: { options: string[], value: string, onChange: (val: string) => void }) {
  return (
    <div className="flex p-1 bg-rail rounded-lg border border-border">
      {options.map(opt => (
        <button
          key={opt}
          onClick={() => onChange(opt)}
          className={`px-4 py-1.5 text-xs font-medium rounded-md transition-all ${value === opt ? 'bg-white shadow-sm text-accent' : 'text-text-secondary hover:text-text-primary'}`}
        >
          {opt}
        </button>
      ))}
    </div>
  );
}

// --- Select Dropdown ---
export function Select({ options, value, onChange, label }: { options: {id: string, name: string}[], value: string, onChange: (val: string) => void, label?: string }) {
  return (
    <div className="relative min-w-[160px]">
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full appearance-none bg-white border border-border text-text-primary py-2 pl-3 pr-10 rounded-xl text-sm font-medium focus:border-accent focus:ring-1 focus:ring-accent outline-none shadow-sm transition-all cursor-pointer"
      >
        {options.map(opt => (
          <option key={opt.id} value={opt.id}>{opt.name}</option>
        ))}
      </select>
      <div className="absolute inset-y-0 right-0 flex items-center pr-3 pointer-events-none text-text-muted">
        <ChevronDown size={14} />
      </div>
    </div>
  );
}

// --- Slider ---
export function Slider({ value, min, max, step, onChange, unit = "" }: { value: number, min: number, max: number, step: number, onChange: (val: number) => void, unit?: string }) {
  return (
    <div className="flex items-center gap-4 min-w-[200px]">
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="flex-1 accent-accent h-1.5 bg-rail rounded-lg appearance-none cursor-pointer"
      />
      <span className="text-xs font-mono font-bold text-accent bg-accent-light px-2 py-1 rounded min-w-[40px] text-center">
        {value}{unit}
      </span>
    </div>
  );
}

// --- Textarea ---
export function SettingTextarea({ value, onChange, placeholder }: { value: string, onChange: (val: string) => void, placeholder: string }) {
  return (
    <textarea
      value={value}
      onChange={(e) => onChange(e.target.value)}
      placeholder={placeholder}
      className="w-full bg-rail/30 border border-border rounded-xl px-4 py-3 text-sm text-text-primary placeholder:text-text-muted outline-none focus:border-accent transition-all min-h-[100px] resize-none chat-scroll"
    />
  );
}
