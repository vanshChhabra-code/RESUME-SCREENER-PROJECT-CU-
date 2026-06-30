import React from "react";
import Icon from "./Icon";

const TONES = {
  brand: "bg-brand-50 text-brand-600",
  green: "bg-emerald-50 text-emerald-600",
  amber: "bg-amber-50 text-amber-600",
  blue: "bg-sky-50 text-sky-600",
  rose: "bg-rose-50 text-rose-600",
};

export default function StatCard({ icon, label, value, hint, tone = "brand" }) {
  return (
    <div className="card p-5 animate-fade-in">
      <div className="flex items-center justify-between">
        <span className={`w-10 h-10 rounded-xl flex items-center justify-center ${TONES[tone]}`}>
          <Icon name={icon} className="w-5 h-5" />
        </span>
      </div>
      <p className="mt-3 text-2xl font-extrabold text-slate-800">{value}</p>
      <p className="text-sm font-medium text-slate-500">{label}</p>
      {hint && <p className="text-xs text-slate-400 mt-1">{hint}</p>}
    </div>
  );
}
