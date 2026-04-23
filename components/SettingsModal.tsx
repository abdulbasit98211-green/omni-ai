'use client';
import { useState } from 'react';
import { 
  X, Settings2, Brain, Zap, MessageSquare, Palette, Lock, 
  Mic2, Sliders, UserCircle, Trash2, Download, ShieldCheck
} from 'lucide-react';
import { 
  SettingsCard, SettingRow, Toggle, Select, Slider, SettingTextarea, SegmentedControl 
} from './SettingControls';
import ConfirmationModal from './ConfirmationModal';
import { MODELS } from '@/lib/models';

type SettingsTab = 'behavior' | 'smart' | 'chat' | 'appearance' | 'privacy' | 'voice' | 'advanced' | 'account';

export default function SettingsModal({ 
  onClose,
  initialSettings,
  onSave
}: { 
  onClose: () => void;
  initialSettings: any;
  onSave: (settings: any) => void;
}) {
  const [activeTab, setActiveTab] = useState<SettingsTab>('behavior');
  const [settings, setSettings] = useState(initialSettings);
  const [showConfirm, setShowConfirm] = useState<{type: string, title: string, message: string} | null>(null);

  const sidebarItems = [
    { id: 'behavior', label: 'AI Behavior', icon: Brain },
    { id: 'smart', label: 'Smart AI', icon: Zap },
    { id: 'chat', label: 'Chat', icon: MessageSquare },
    { id: 'appearance', label: 'Appearance', icon: Palette },
    { id: 'privacy', label: 'Privacy', icon: Lock },
    { id: 'voice', label: 'Voice', icon: Mic2 },
    { id: 'advanced', label: 'Advanced', icon: Sliders },
    { id: 'account', label: 'Account', icon: UserCircle },
  ];

  const updateSetting = (key: string, value: any) => {
    const newSettings = { ...settings, [key]: value };
    setSettings(newSettings);
    onSave(newSettings); // Auto-save locally
  };

  const handleAction = (type: string) => {
    if (type === 'clear-chats') {
      setShowConfirm({
        type: 'clear-chats',
        title: 'Clear All Chats?',
        message: 'This will permanently delete all your conversation history. This action cannot be undone.'
      });
    } else if (type === 'delete-account') {
       setShowConfirm({
        type: 'delete-account',
        title: 'Delete All Data?',
        message: 'This will wipe your entire profile, settings, and history from our local server. Are you absolutely sure?'
      });
    }
  };

  const executeConfirmedAction = () => {
    // In a real app, this would call specialized functions
    console.log(`Action executed: ${showConfirm?.type}`);
    setShowConfirm(null);
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4 sm:p-6 transition-all">
      <div 
        className="bg-white rounded-3xl shadow-2xl w-full max-w-5xl h-[85vh] flex overflow-hidden animate-in fade-in zoom-in-95 duration-200"
        onClick={e => e.stopPropagation()}
      >
        {/* Sidebar */}
        <aside className="w-[240px] bg-rail/30 border-r border-border hidden md:flex flex-col">
          <div className="px-6 py-6 border-b border-border bg-white/50">
            <h2 className="text-xl font-bold text-text-primary flex items-center gap-2.5">
              <Settings2 size={22} className="text-accent" />
              Settings
            </h2>
          </div>
          
          <nav className="flex-1 overflow-y-auto p-3 flex flex-col gap-1">
            {sidebarItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id as SettingsTab)}
                  className={`flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium transition-all ${isActive ? 'bg-white shadow-sm border border-border/50 text-accent' : 'text-text-secondary hover:bg-white/50 hover:text-text-primary'}`}
                >
                  <Icon size={18} className={isActive ? 'text-accent' : 'text-text-muted'} />
                  {item.label}
                </button>
              );
            })}
          </nav>
        </aside>

        {/* Content Area */}
        <div className="flex-1 flex flex-col bg-main h-full overflow-hidden">
          {/* Header (Mobile + Nav Title) */}
          <header className="px-6 py-5 border-b border-border flex items-center justify-between bg-white shrink-0">
            <div className="flex items-center gap-3">
              <div className="md:hidden p-2 bg-rail rounded-lg text-accent">
                <Settings2 size={20} />
              </div>
              <h3 className="text-lg font-bold text-text-primary">
                {sidebarItems.find(i => i.id === activeTab)?.label}
              </h3>
            </div>
            <button 
              onClick={onClose} 
              className="p-2 hover:bg-rail rounded-full transition-colors text-text-muted hover:text-text-primary outline-none"
            >
              <X size={20} />
            </button>
          </header>

          {/* Scrollable Settings Panel */}
          <div className="flex-1 overflow-y-auto chat-scroll p-6 lg:p-8 bg-rail/10">
            <div className="max-w-3xl mx-auto flex flex-col gap-2 animate-in slide-in-from-bottom-2 duration-300">
              
              {/* --- AI Behavior --- */}
              {activeTab === 'behavior' && (
                <div className="space-y-6">
                  <SettingsCard>
                    <SettingRow label="Default Model" description="Pick your preferred AI brain for new conversations.">
                      <Select 
                        options={MODELS.map(m => ({id: m.id, name: m.name}))} 
                        value={settings.defaultModel} 
                        onChange={(val) => updateSetting('defaultModel', val)}
                      />
                    </SettingRow>
                    <SettingRow label="Response Style" description="Choose how much detail the AI should provide by default.">
                      <SegmentedControl 
                        options={['Concise', 'Balanced', 'Detailed']} 
                        value={settings.responseStyle} 
                        onChange={(val) => updateSetting('responseStyle', val)}
                      />
                    </SettingRow>
                    <SettingRow label="Interaction Tone" description="Set the personality of your AI assistant.">
                       <Select 
                        options={[
                          {id: 'professional', name: 'Professional'},
                          {id: 'friendly', name: 'Friendly'},
                          {id: 'teacher', name: 'Teacher'}
                        ]} 
                        value={settings.tone} 
                        onChange={(val) => updateSetting('tone', val)}
                      />
                    </SettingRow>
                  </SettingsCard>

                  <div className="px-1">
                    <label className="text-[14px] font-bold text-text-primary block mb-2">Custom Instructions</label>
                    <p className="text-[12px] text-text-muted mb-3 leading-relaxed">
                      Provide specific contexts or rules for every chat. E.g., "Always format code in Python," or "Speak to me as if I am a beginner."
                    </p>
                    <SettingTextarea 
                      value={settings.customInstructions} 
                      onChange={(val) => updateSetting('customInstructions', val)}
                      placeholder="How should the AI respond to you? What should it know about you to provide better answers?" 
                    />
                  </div>
                </div>
              )}

              {/* --- Smart AI --- */}
              {activeTab === 'smart' && (
                <div className="space-y-4">
                  <SettingsCard title="Intelligence Routing">
                    <SettingRow label="Auto Model Routing" description="Automatically switch models based on prompt complexity.">
                      <Toggle enabled={settings.autoRouting} onChange={(v) => updateSetting('autoRouting', v)} />
                    </SettingRow>
                    <SettingRow label="Preferred Comparison" description="Enable side-by-side model benchmarking.">
                      <Toggle enabled={settings.compareMode} onChange={(v) => updateSetting('compareMode', v)} />
                    </SettingRow>
                  </SettingsCard>
                </div>
              )}

              {/* --- Chat --- */}
              {activeTab === 'chat' && (
                <div className="space-y-4">
                  <SettingsCard title="Conversation History">
                    <SettingRow label="Save History" description="Store your chats in the local database for later access.">
                      <Toggle enabled={settings.saveHistory} onChange={(v) => updateSetting('saveHistory', v)} />
                    </SettingRow>
                    <SettingRow label="Auto-Save Interval" description="Automatically save progress every 60 seconds.">
                      <Toggle enabled={settings.autoSave} onChange={(v) => updateSetting('autoSave', v)} />
                    </SettingRow>
                  </SettingsCard>

                  <SettingsCard title="Data Actions">
                    <div className="px-6 py-4 flex gap-3">
                      <button 
                        onClick={() => handleAction('clear-chats')}
                        className="flex-1 flex items-center justify-center gap-2 py-3 bg-red-50 text-red-600 rounded-xl border border-red-100 hover:bg-red-100 transition-all font-semibold text-sm"
                      >
                        <Trash2 size={16} />
                        Clear All History
                      </button>
                      <button className="flex-1 flex items-center justify-center gap-2 py-3 bg-rail text-text-primary rounded-xl border border-border hover:bg-white transition-all font-semibold text-sm">
                        <Download size={16} />
                        Export Data
                      </button>
                    </div>
                  </SettingsCard>
                </div>
              )}

              {/* --- Appearance --- */}
              {activeTab === 'appearance' && (
                <div className="space-y-4">
                  <SettingsCard>
                    <SettingRow label="Theme" description="Switch between Light, Dark, or follow your Mac/Windows settings.">
                      <SegmentedControl 
                        options={['Light', 'Dark', 'System']} 
                        value={settings.theme} 
                        onChange={(val) => updateSetting('theme', val)}
                      />
                    </SettingRow>
                    <SettingRow label="Font Size" description="Adjust text legibility for comfortable reading.">
                       <Select 
                        options={[
                          {id: 'small', name: 'Small'},
                          {id: 'medium', name: 'Medium'},
                          {id: 'large', name: 'Large'}
                        ]} 
                        value={settings.fontSize} 
                        onChange={(val) => updateSetting('fontSize', val)}
                      />
                    </SettingRow>
                    <SettingRow label="Chat Density" description="Show more messages at once with a compact view.">
                      <SegmentedControl 
                        options={['Compact', 'Comfortable']} 
                        value={settings.chatDensity} 
                        onChange={(val) => updateSetting('chatDensity', val)}
                      />
                    </SettingRow>
                  </SettingsCard>
                </div>
              )}

              {/* --- Privacy --- */}
              {activeTab === 'privacy' && (
                <div className="space-y-4">
                  <SettingsCard>
                    <SettingRow 
                      label="Anonymous Training" 
                      description="Use my chat data to improve OmniAI's intent recognition model (locally)."
                      icon={ShieldCheck}
                    >
                      <Toggle enabled={settings.dataTraining} onChange={(v) => updateSetting('dataTraining', v)} />
                    </SettingRow>
                    <SettingRow label="Local-Only Mode" description="Disable all cloud-based features for maximum privacy.">
                      <Toggle enabled={settings.localOnly} onChange={(v) => updateSetting('localOnly', v)} />
                    </SettingRow>
                  </SettingsCard>
                </div>
              )}

              {/* --- Voice --- */}
              {activeTab === 'voice' && (
                <div className="space-y-4">
                  <SettingsCard>
                    <SettingRow label="Voice Input" description="Enable microphone support for dictating prompts.">
                      <Toggle enabled={settings.voiceInput} onChange={(v) => updateSetting('voiceInput', v)} />
                    </SettingRow>
                    <SettingRow label="Hands-Free Sending" description="Automatically send the prompt after you stop speaking.">
                      <Toggle enabled={settings.autoSendVoice} onChange={(v) => updateSetting('autoSendVoice', v)} />
                    </SettingRow>
                  </SettingsCard>
                </div>
              )}

              {/* --- Advanced --- */}
              {activeTab === 'advanced' && (
                <div className="space-y-4">
                  <SettingsCard title="Inference Controls">
                    <SettingRow label="Temperature" description="Higher values make responses more creative but less predictable.">
                      <Slider value={settings.temperature} min={0} max={1} step={0.1} onChange={(v) => updateSetting('temperature', v)} />
                    </SettingRow>
                    <SettingRow label="Max Tokens" description="Limit the length of AI responses to conserve credits.">
                      <input 
                        type="number"
                        value={settings.maxTokens}
                        onChange={(e) => updateSetting('maxTokens', parseInt(e.target.value))}
                        className="bg-rail border border-border rounded-lg px-3 py-1.5 text-sm font-bold text-accent outline-none w-24 text-center focus:border-accent"
                      />
                    </SettingRow>
                  </SettingsCard>
                  <SettingsCard title="Engine Flags">
                    <SettingRow label="Streaming" description="Show response as it's generated (faster interaction).">
                      <Toggle enabled={settings.streaming} onChange={(v) => updateSetting('streaming', v)} />
                    </SettingRow>
                    <SettingRow label="Debug Mode" description="Show raw JSON payloads and latent tokens in the UI.">
                      <Toggle enabled={settings.debugMode} onChange={(v) => updateSetting('debugMode', v)} />
                    </SettingRow>
                  </SettingsCard>
                </div>
              )}

              {/* --- Account --- */}
              {activeTab === 'account' && (
                <div className="space-y-4">
                  <SettingsCard title="Profile Information">
                    <SettingRow label="User" description="basit@deepmind.com">
                       <span className="px-3 py-1 bg-accent-light text-accent text-[10px] font-bold rounded-full border border-accent/20">FREE PLAN</span>
                    </SettingRow>
                     <SettingRow label="API Key" description="Store your OpenRouter key locally for this browser session.">
                      <input 
                        type="password"
                        value={settings.apiKey}
                        placeholder="sk-or-v1-..."
                        onChange={(e) => updateSetting('apiKey', e.target.value)}
                        className="bg-rail border border-border rounded-lg px-4 py-2 text-sm text-text-primary outline-none w-full max-w-[240px] focus:border-accent"
                      />
                    </SettingRow>
                  </SettingsCard>
                  
                  <button 
                    onClick={() => handleAction('delete-account')}
                    className="w-full flex items-center justify-center gap-2 py-4 text-[#D4537E] font-bold text-sm bg-white border border-border hover:bg-red-50 rounded-2xl transition-all"
                  >
                    <Trash2 size={18} />
                    Wipe All Local Storage & Delete Profile
                  </button>
                </div>
              )}

            </div>
          </div>
          
          {/* Footer Branding */}
          <footer className="px-8 py-4 bg-white border-t border-border flex items-center justify-center gap-2 shrink-0">
             <span className="text-[11px] font-medium text-text-muted">OmniAI Engine v1.4.2</span>
             <span className="w-1 h-1 bg-border rounded-full"></span>
             <span className="text-[11px] font-medium text-text-muted">All rights reserved</span>
          </footer>
        </div>
      </div>

      {showConfirm && (
        <ConfirmationModal 
          title={showConfirm.title}
          message={showConfirm.message}
          onConfirm={executeConfirmedAction}
          onCancel={() => setShowConfirm(null)}
        />
      )}
    </div>
  )
}
