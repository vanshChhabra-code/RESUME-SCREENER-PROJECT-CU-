-- Resume Screener — MySQL schema
-- Run once before starting the Flask app. The app's SQLAlchemy models will
-- create tables automatically via db.create_all(); this script is provided
-- for manual database setup / documentation purposes.

CREATE DATABASE IF NOT EXISTS resume_screener_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE resume_screener_db;

CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(120) NOT NULL,
    email           VARCHAR(120) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role            ENUM('admin', 'recruiter', 'candidate') NOT NULL,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_email (email)
);

CREATE TABLE IF NOT EXISTS jobs (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    recruiter_id        INT NOT NULL,
    title               VARCHAR(200) NOT NULL,
    description         TEXT NOT NULL,
    required_skills     TEXT NOT NULL,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (recruiter_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS resumes (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id        INT NOT NULL,
    file_path           VARCHAR(500) NOT NULL,
    original_filename   VARCHAR(255) NOT NULL,
    parsed_text         LONGTEXT NOT NULL,
    uploaded_at         DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (candidate_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS applications (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id        INT NOT NULL,
    job_id              INT NOT NULL,
    resume_id           INT NOT NULL,
    score               FLOAT NOT NULL DEFAULT 0,
    matched_skills      TEXT,
    missing_skills      TEXT,
    applied_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (candidate_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
    FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE CASCADE,
    UNIQUE KEY uq_candidate_job (candidate_id, job_id)
);
