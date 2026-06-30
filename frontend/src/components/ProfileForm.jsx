import React from "react";
import TagInput from "./ui/TagInput";

const GENDERS = ["Male", "Female", "Other", "Prefer not to say"];
const QUALIFICATIONS = ["Diploma", "Bachelor's", "Master's", "PhD"];
const COMPANY_TYPES = [
  "Product-based", "Service-based", "Software", "Startup", "Consultancy", "Other",
];

/**
 * Role-aware profile fields. `data` is the profile object, `setData` replaces it.
 * Used by both the registration wizard and the standalone Profile page.
 */
export default function ProfileForm({ role, data, setData }) {
  const set = (key) => (e) =>
    setData({ ...data, [key]: e.target.value });
  const setVal = (key) => (val) => setData({ ...data, [key]: val });

  if (role === "recruiter") {
    return (
      <div className="space-y-4">
        <div>
          <label className="label">Company Name</label>
          <input className="input" value={data.company_name || ""}
                 onChange={set("company_name")} placeholder="e.g. TechCorp" />
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="label">Company Type</label>
            <select className="input" value={data.company_type || ""}
                    onChange={set("company_type")}>
              <option value="">Select...</option>
              {COMPANY_TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Your Designation</label>
            <input className="input" value={data.designation || ""}
                   onChange={set("designation")} placeholder="e.g. HR Manager" />
          </div>
        </div>
        <div>
          <label className="label">Company Website</label>
          <input className="input" value={data.company_website || ""}
                 onChange={set("company_website")} placeholder="company.com" />
        </div>
        <div>
          <label className="label">Company Description</label>
          <textarea className="input min-h-[90px] resize-y"
                    value={data.company_description || ""}
                    onChange={set("company_description")}
                    placeholder="What does your company do?" />
        </div>
      </div>
    );
  }

  // candidate
  return (
    <div className="space-y-4">
      <div className="grid sm:grid-cols-3 gap-4">
        <div>
          <label className="label">Age</label>
          <input type="number" className="input" value={data.age || ""}
                 onChange={set("age")} placeholder="25" min="16" max="80" />
        </div>
        <div>
          <label className="label">Gender</label>
          <select className="input" value={data.gender || ""} onChange={set("gender")}>
            <option value="">Select...</option>
            {GENDERS.map((g) => <option key={g} value={g}>{g}</option>)}
          </select>
        </div>
        <div>
          <label className="label">Experience (years)</label>
          <input type="number" className="input" step="0.5" min="0"
                 value={data.total_experience_years ?? ""}
                 onChange={set("total_experience_years")} placeholder="3" />
        </div>
      </div>
      <div>
        <label className="label">Address</label>
        <input className="input" value={data.address || ""}
               onChange={set("address")} placeholder="City, Country" />
      </div>
      <div>
        <label className="label">Highest Qualification</label>
        <select className="input" value={data.highest_qualification || ""}
                onChange={set("highest_qualification")}>
          <option value="">Select...</option>
          {QUALIFICATIONS.map((q) => <option key={q} value={q}>{q}</option>)}
        </select>
      </div>
      <div className="grid sm:grid-cols-3 gap-4">
        <div className="sm:col-span-2">
          <label className="label">Bachelor's Degree</label>
          <input className="input" value={data.bachelors_degree || ""}
                 onChange={set("bachelors_degree")}
                 placeholder="e.g. B.Tech Computer Science" />
        </div>
        <div>
          <label className="label">Year</label>
          <input type="number" className="input" value={data.bachelors_year || ""}
                 onChange={set("bachelors_year")} placeholder="2020" />
        </div>
      </div>
      <div className="grid sm:grid-cols-3 gap-4">
        <div className="sm:col-span-2">
          <label className="label">Master's Degree <span className="text-slate-400 font-normal">(optional)</span></label>
          <input className="input" value={data.masters_degree || ""}
                 onChange={set("masters_degree")} placeholder="e.g. MCA" />
        </div>
        <div>
          <label className="label">Year</label>
          <input type="number" className="input" value={data.masters_year || ""}
                 onChange={set("masters_year")} placeholder="2022" />
        </div>
      </div>
      <div>
        <label className="label">Job Titles You're Looking For</label>
        <TagInput value={data.desired_titles || []}
                  onChange={setVal("desired_titles")}
                  placeholder="Type a title and press Enter" />
      </div>
      <div>
        <label className="label">Your Skills</label>
        <TagInput value={data.skills || []}
                  onChange={setVal("skills")}
                  placeholder="Type a skill and press Enter" />
      </div>
    </div>
  );
}
