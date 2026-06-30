import React from "react";

const TONES = {
  brand: "bg-brand-50 text-brand-700",
  green: "bg-emerald-50 text-emerald-700",
  red: "bg-rose-50 text-rose-700",
  amber: "bg-amber-50 text-amber-700",
  slate: "bg-slate-100 text-slate-600",
  blue: "bg-sky-50 text-sky-700",
};

export default function Badge({ children, tone = "slate", className = "" }) {
  return (
    <span className={`chip ${TONES[tone] || TONES.slate} ${className}`}>
      {children}
    </span>
  );
}

const STATUS_TONE = {
  applied: "blue",
  shortlisted: "green",
  rejected: "red",
};

export function StatusBadge({ status }) {
  return (
    <Badge tone={STATUS_TONE[status] || "slate"} className="capitalize">
      {status}
    </Badge>
  );
}

export function ScoreBadge({ score }) {
  const v = Number(score) || 0;
  const tone = v >= 70 ? "green" : v >= 40 ? "amber" : "red";
  return <Badge tone={tone}>{v.toFixed(0)}% match</Badge>;
}
