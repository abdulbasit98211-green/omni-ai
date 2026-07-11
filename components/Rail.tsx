'use client';
import { useState } from 'react';
import { useSession, signOut } from 'next-auth/react';
import { SquarePen, Search, Bookmark, Grid2x2, MessageSquare, SlidersHorizontal, Settings, HelpCircle, PanelLeftClose, PanelLeft, Pencil, Trash2, LogOut } from 'lucide-react';
import { MODELS } from '@/lib/models';

export default function Rail({
  activeChatId,
  setActiveChatId,
  historyItems = [],
  onSearchClick,
  onMyStuffClick,
  onSettingsClick,
  onHelpClick
}: {
  activeChatId: string | null;
  setActiveChatId: (id: string) => void;
  historyItems?: any[];
  onSearchClick?: () => void;
  onMyStuffClick?: () => void;
  onSettingsClick?: () => void;
  onHelpClick?: () => void;
}) {
  const { data: session } = useSession();
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState('');

  const userEmail = session?.user?.email ?? '';
  const userInitial = userEmail ? userEmail[0].toUpperCase() : '?';

  const topIcons = [
    { icon: SquarePen, tooltip: 'New Chat', active: !activeChatId, title: 'New Chat', action: () => setActiveChatId('new') },
    { icon: Search, tooltip: 'Search', title: 'Search', action: onSearchClick },
    { icon: Bookmark, tooltip: 'My Stuff', title: 'My Stuff', action: onMyStuffClick },
    { icon: Grid2x2, tooltip: 'Projects', title: 'Projects' },
    { icon: MessageSquare, tooltip: 'Chats', title: 'Chats' },
    { icon: SlidersHorizontal, tooltip: 'Customize', title: 'Customize' },
  ];

  const bottomIcons = [
    { icon: Settings, tooltip: 'Settings', title: 'Settings', action: onSettingsClick },
    { icon: HelpCircle, tooltip: 'Help', title: 'Help', action: onHelpClick },
  ];

  const filtered = historyItems.filter(h => h.title.toLowerCase().includes(search.toLowerCase()));

  const renderIcon = (item: any, idx: number) => {
    const Icon = item.icon;
    return (
      <div 
        key={idx} 
        onClick={item.action}
        className={`relative group flex items-center h-12 w-full cursor-pointer transition-colors ${isOpen ? 'px-4' : 'justify-center'} ${item.active ? 'bg-white border-l-[3px] border-accent text-accent' : 'text-text-secondary border-l-[3px] border-transparent hover:text-text-primary hover:bg-white/50'}`}
      >
        <Icon size={18} className="shrink-0" />

        {isOpen && (
          <span className={`ml-3 text-sm font-medium ${item.active ? 'text-text-primary' : ''}`}>
            {item.title}
          </span>
        )}

        {!isOpen && (
          <div className="absolute left-[64px] bg-black bg-opacity-80 text-white text-[11px] px-2 py-1 flex items-center justify-center rounded whitespace-nowrap opacity-0 group-hover:opacity-100 pointer-events-none z-50">
            {item.tooltip}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className={`h-full bg-rail border-r border-border flex flex-col pt-4 pb-4 hidden lg:flex shrink-0 transition-all duration-300 ease-in-out ${isOpen ? 'w-[260px]' : 'w-[56px]'}`}>

      {/* Toggle Button */}
      <div className={`flex items-center mb-2 ${isOpen ? 'px-4 justify-between' : 'justify-center'}`}>
        {isOpen && <span className="font-semibold text-text-primary text-sm tracking-wide">Menu</span>}
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="text-text-secondary hover:text-text-primary outline-none transition-colors"
          title={isOpen ? "Close Sidebar" : "Open Sidebar"}
        >
          {isOpen ? <PanelLeftClose size={18} /> : <PanelLeft size={18} />}
        </button>
      </div>

      {/* Upper Icons */}
      <div className="flex flex-col w-full shrink-0">
        {topIcons.map(renderIcon)}
      </div>

      {/* History section */}
      <div className="flex-1 flex flex-col overflow-hidden w-full relative">
        {isOpen && (
          <div className="flex flex-col h-full opacity-100 transition-opacity duration-300">
            <div className="px-4 py-3">
              <div className="relative">
                <Search size={14} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-text-muted" />
                <input
                  type="text"
                  placeholder="Search history..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full bg-white border border-border pl-8 pr-3 py-1.5 rounded-md text-[13px] outline-none focus:border-accent text-text-primary focus:shadow-sm transition-all placeholder:text-text-muted"
                />
              </div>
            </div>

            <div className="flex-1 overflow-y-auto chat-scroll px-3 flex flex-col gap-1 pb-2">
              {filtered.length > 0 ? (
                <div className="mb-2 w-full">
                  <div className="text-[10px] uppercase tracking-wider text-text-muted ml-2 mb-1.5 mt-2 font-medium">RECENT CHATS</div>
                  <div className="flex flex-col gap-[2px]">
                    {filtered.map(item => {
                      const modelConfig = MODELS.find(m => m.id === item.model);
                      const isActive = activeChatId === item.id;
                      return (
                        <div
                          key={item.id}
                          title={item.preview || item.title}
                          onClick={() => setActiveChatId(item.id)}
                          className={`group flex items-center px-2 py-1.5 rounded-md cursor-pointer text-sm ${isActive ? 'bg-white shadow-[0_1px_2px_rgba(0,0,0,0.05)] border border-border/50 text-text-primary font-medium' : 'hover:bg-[#E8E4DC] text-text-secondary border border-transparent'} transition-colors w-full overflow-hidden`}
                        >
                          <div className="w-1.5 h-1.5 rounded-full shrink-0 mr-2.5" style={{ backgroundColor: modelConfig?.color || '#ccc' }}></div>
                          <span className="truncate flex-1 text-[13px] tracking-tight">{item.title}</span>
                          <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity ml-1 shrink-0">
                            <button className="text-text-muted hover:text-text-primary p-0.5 rounded outline-none" title="Rename"><Pencil size={12} /></button>
                            <button className="text-text-muted hover:text-[#D4537E] p-0.5 rounded outline-none" title="Delete"><Trash2 size={12} /></button>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>
              ) : (
                <div className="text-center py-10 opacity-40">
                  <MessageSquare size={24} className="mx-auto mb-2" />
                  <p className="text-[11px]">No history yet</p>
                </div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Bottom — settings, help, user profile */}
      <div className="flex flex-col w-full shrink-0 mt-2">
        {bottomIcons.map(renderIcon)}

        {/* User profile + sign out */}
        <div
          className={`relative group flex items-center h-12 w-full cursor-pointer transition-colors border-l-[3px] border-transparent hover:bg-white/50 ${isOpen ? 'px-4' : 'justify-center'}`}
          onClick={() => signOut({ callbackUrl: '/login' })}
          title="Sign out"
        >
          {/* Avatar circle */}
          <div className="w-[22px] h-[22px] rounded-full flex items-center justify-center shrink-0 text-white text-[11px] font-bold"
            style={{ background: '#534AB7' }}>
            {userInitial}
          </div>

          {isOpen && (
            <div className="ml-3 flex-1 min-w-0">
              <div className="text-[12px] font-medium text-text-primary truncate">{userEmail}</div>
              <div className="text-[10px] text-text-muted flex items-center gap-1">
                <LogOut size={9} /> Sign out
              </div>
            </div>
          )}

          {!isOpen && (
            <div className="absolute left-[64px] bg-black bg-opacity-80 text-white text-[11px] px-2 py-1 rounded whitespace-nowrap opacity-0 group-hover:opacity-100 pointer-events-none z-50">
              Sign out ({userEmail})
            </div>
          )}
        </div>
      </div>

    </div>
  );
}
