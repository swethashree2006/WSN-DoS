import React from 'react';
import { MdWarning } from 'react-icons/md';

const AlertBanner = ({ visible }) => {
  if (!visible) return null;

  return (
    <div className="alert-flash rounded-lg px-4 py-3 flex items-center gap-3 shadow-md shadow-red-900/40 border border-red-700/80">
      <MdWarning className="text-yellow-300 text-2xl" />
      <div>
        <p className="font-semibold tracking-wide">DoS Attack Detected</p>
        <p className="text-xs text-red-100/90">
          Immediate attention required. Investigate network traffic and isolate
          suspicious nodes.
        </p>
      </div>
    </div>
  );
};

export default AlertBanner;