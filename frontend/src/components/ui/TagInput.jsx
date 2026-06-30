import React, { useState } from "react";
import Icon from "./Icon";

/**
 * Chip-style multi-value input. `value` is an array of strings.
 * Type and press Enter (or comma) to add; Backspace on empty removes the last.
 */
export default function TagInput({ value = [], onChange, placeholder = "" }) {
  const [draft, setDraft] = useState("");

  const add = () => {
    const v = draft.trim().replace(/,$/, "").trim();
    if (v && !value.includes(v)) onChange([...value, v]);
    setDraft("");
  };
  const remove = (t) => onChange(value.filter((x) => x !== t));

  return (
    <div className="input flex flex-wrap gap-1.5 items-center !py-2 cursor-text">
      {value.map((t) => (
        <span key={t} className="chip bg-brand-50 text-brand-700">
          {t}
          <button type="button" onClick={() => remove(t)} className="hover:text-brand-900">
            <Icon name="x" className="w-3 h-3" />
          </button>
        </span>
      ))}
      <input
        className="flex-1 min-w-[120px] outline-none text-sm bg-transparent"
        value={draft}
        placeholder={value.length ? "" : placeholder}
        onChange={(e) => setDraft(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === ",") {
            e.preventDefault();
            add();
          } else if (e.key === "Backspace" && !draft && value.length) {
            remove(value[value.length - 1]);
          }
        }}
        onBlur={add}
      />
    </div>
  );
}
