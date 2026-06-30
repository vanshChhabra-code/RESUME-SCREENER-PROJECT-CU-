import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";

import Landing from "./pages/Landing";
import Login from "./pages/Login";
import Register from "./pages/Register";

import FindJobs from "./pages/candidate/FindJobs";
import MyResumes from "./pages/candidate/MyResumes";
import MyApplications from "./pages/candidate/MyApplications";
import RecruiterJobs from "./pages/recruiter/RecruiterJobs";
import JobDetail from "./pages/recruiter/JobDetail";
import Analytics from "./pages/Analytics";
import Users from "./pages/admin/Users";
import Profile from "./pages/Profile";

// Redirect /app to the right landing page for each role.
// New users without a completed profile go to the profile page first.
function AppHome() {
  const { user } = useAuth();
  if (user?.role === "admin") return <Navigate to="/app/analytics" replace />;
  if (user && !user.has_profile) return <Navigate to="/app/profile" replace />;
  return <Navigate to="/app/jobs" replace />;
}

// /app/jobs renders a different page depending on the role
function JobsDispatch() {
  const { user } = useAuth();
  if (user?.role === "candidate") return <FindJobs />;
  if (user?.role === "recruiter") return <RecruiterJobs />;
  return <Navigate to="/app/analytics" replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route
        path="/app"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<AppHome />} />
        <Route path="jobs" element={<JobsDispatch />} />
        <Route
          path="jobs/:id"
          element={
            <ProtectedRoute roles={["recruiter", "admin"]}>
              <JobDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="resumes"
          element={
            <ProtectedRoute roles={["candidate"]}>
              <MyResumes />
            </ProtectedRoute>
          }
        />
        <Route
          path="applications"
          element={
            <ProtectedRoute roles={["candidate"]}>
              <MyApplications />
            </ProtectedRoute>
          }
        />
        <Route
          path="analytics"
          element={
            <ProtectedRoute roles={["recruiter", "admin"]}>
              <Analytics />
            </ProtectedRoute>
          }
        />
        <Route
          path="users"
          element={
            <ProtectedRoute roles={["admin"]}>
              <Users />
            </ProtectedRoute>
          }
        />
        <Route
          path="profile"
          element={
            <ProtectedRoute roles={["candidate", "recruiter"]}>
              <Profile />
            </ProtectedRoute>
          }
        />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
