import React, { useState, useEffect, useRef } from 'react';

type Page = 'login' | 'home' | 'upload' | 'chat' | 'result' | 'history' | 'detail';

interface PageSelectorProps {
  currentPage: Page;
  onPageChange: (page: Page) => void;
}

export default function PageSelector({ currentPage, onPageChange }: PageSelectorProps) {
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const pages: { id: Page; label: string }[] = [
    { id: 'login', label: '1. 登录/注册' },
    { id: 'home', label: '2. 主页' },
    { id: 'upload', label: '3. 简历上传' },
    { id: 'chat', label: '4. 面试对话' },
    { id: 'result', label: '6. 面试结果' },
    { id: 'history', label: '7. 面试历史' },
    { id: 'detail', label: '8. 历史详情' },
  ];

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  return (
    <div ref={containerRef} className="fixed bottom-4 left-1/2 -translate-x-1/2 z-50 flex flex-col items-center gap-3">
      <div 
        className={`transition-all duration-500 cubic-bezier(0.4, 0, 0.2, 1) transform origin-bottom ${
          isOpen 
            ? 'translate-y-0 opacity-100 visible scale-100' 
            : 'translate-y-8 opacity-0 invisible scale-95 pointer-events-none'
        }`}
      >
        <div className="bg-white/90 backdrop-blur-lg rounded-2xl shadow-2xl p-3 border-2 border-gray-200">
          <p className="text-center mb-2 px-2 text-gray-700">页面导航</p>
          <div className="flex gap-2 flex-wrap justify-center max-w-4xl">
            {pages.map((page) => (
              <button
                key={page.id}
                onClick={() => {
                  onPageChange(page.id);
                  setIsOpen(false);
                }}
                className={`px-3 py-2 rounded-lg transition-all ${
                  currentPage === page.id
                    ? 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white shadow-md'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {page.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`px-6 py-2 rounded-full shadow-lg backdrop-blur-md transition-all duration-300 font-medium flex items-center gap-2 ${
          isOpen 
            ? 'bg-gray-100 text-gray-600 hover:bg-gray-200' 
            : 'bg-gradient-to-r from-blue-500 to-indigo-600 text-white hover:shadow-xl hover:-translate-y-0.5'
        }`}
      >
        <span>{isOpen ? '✕' : '☰'}</span>
        <span>{isOpen ? '收起导航' : '页面导航'}</span>
      </button>
    </div>
  );
}
