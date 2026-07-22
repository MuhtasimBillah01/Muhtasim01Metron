import React from 'react';

const GlassCard = ({ children, className = '', title }) => {
  return (
    <div className={`bg-[#191c24]/60 backdrop-blur-md border border-gray-800 rounded-xl p-6 shadow-xl ${className}`}>
      {title && <h3 className="text-lg font-semibold text-gray-100 mb-4">{title}</h3>}
      {children}
    </div>
  );
};

export default GlassCard;
