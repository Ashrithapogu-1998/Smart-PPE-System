# 🛡️ Smart PPE – AI-Based Worker Safety Monitoring System

[![Python Flask](https://img.shields.io/badge/Backend-Flask-black?style=for-the-badge&logo=flask)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-blue?style=for-the-badge&logo=sqlite)](https://www.sqlite.org/)
[![Render Live](https://img.shields.io/badge/Status-Live%20on%20Render-success?style=for-the-badge&logo=render)](https://smart-ppe-system.onrender.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

An intelligent web application designed to improve industrial worker safety by enforcing role-based Personal Protective Equipment (PPE) compliance using AI-powered computer vision and automated safety verification workflows.

---

## 🚀 Live Demo
🌐 **Access the Live App:** [https://smart-ppe-system.onrender.com](https://smart-ppe-system.onrender.com)

---

## 🎯 Problem Statement & Objective
Industrial accidents in high-risk sectors (construction, coal mines, chemical plants, manufacturing, and healthcare) often occur due to missing or improper PPE. Traditional manual verification is inconsistent and prone to human error.

**Objective:** Build an automated, real-time safety verification portal that identifies workers, checks assigned job roles, scans for required PPE equipment via AI/computer vision, and instantly alerts supervisors regarding safety violations.

---

## ✨ Key Features

1. **Role-Based Access Control (RBAC):**
   - **Worker Portal:** Register with specific job roles, upload/scan PPE equipment, and track compliance history.
   - **Supervisor / Admin Portal:** Monitor real-time safety statistics, review detection logs, verify compliance, and export safety reports.

2. **Custom Job Roles & Dynamic PPE Checklists:**
   - Automatically assigns required safety gear based on the worker's profession:
     - *Construction Worker / Coal Miner:* Helmet, Gloves, Goggles, Vest, Shoes.
     - *Electrician / Welder / Chemical Handler:* Helmet, Goggles, Mask/Respirator, Vest, Shoes.
     - *Doctor / Nurse / Lab Tech:* Face Mask, Gloves, Goggles.
     - *Firefighter:* Helmet, Gloves, Shoes, Vest, Respirator.

3. **AI & Computer Vision Scanner:**
   - Supports image uploads and live device camera capture.
   - Detects safety gear (Helmet, Gloves, Goggles, Mask, Vest, Shoes) with confidence scores and bounding boxes.
   - Highlights missing equipment instantly.

4. **Safety Verification & Alert System:**
   - Instant "Pass", "Partial", or "Fail" safety status indicators.
   - One-click "Report to Supervisor" alert trigger for violations.
   - Supervisor verification workflow (`/verify` & `/alert` endpoints).

5. **Audit Logs & Compliance Reporting:**
   - Complete audit trail tracking login, scan, verification, and alert actions.
   - **CSV Export:** Download full detection history for compliance audits.

6. **Progressive Web App (PWA):**
   - Fully responsive mobile-first design.
   - Installable on mobile devices as a native application (`manifest.json` + Service Worker).

---

## 🛠️ Technology Stack

- **Frontend:** HTML5, CSS3, JavaScript (Vanilla), Responsive Flex/Grid Layouts
- **Backend:** Python 3.11, Flask, Werkzeug Security, Flask-Session
- **AI/Computer Vision:** OpenCV (`cv2`), YOLO Object Detection Pipeline
- **Database:** SQLite with automated schema migrations
- **Deployment & Hosting:** Render (Cloud PaaS), Gunicorn WSGI server

---

## ⚙️ Local Installation & Setup

To run this project locally on your machine, follow these steps:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Ashrithapogu-1998/Smart-PPE-System.git
   cd Smart-PPE-System
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate   # On Windows
   # source venv/bin/activate  # On macOS/Linux
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Open in browser:**
   ```text
   http://127.0.0.1:5000
   ```

---

## 📊 Database Schema

- **`workers`**: Stores user credentials, hashed passwords, access roles, job roles, salary, and profile photos.
- **`job_roles`**: Reference table containing industry roles and descriptions.
- **`ppe_requirements`**: Maps each job role to its mandatory PPE items.
- **`detection_history`**: Records every scan with detected items, missing items, safety status, and verification flags.
- **`audit_logs`**: System audit trail tracking critical security and safety events.

---

## 📸 Screenshots & Workflow

1. **Landing & Authentication:** Secure sign-in / registration with role selection.
2. **Worker Dashboard:** View role requirements, browse/scan photo, inspect missing equipment.
3. **Admin Dashboard:** Overview of total detections, alert counts, pass rates, and worker logs.
4. **CSV Reports:** Export compliance data with a single click.

---

## ⚠️ Disclaimer
*This system is designed as a prototype and secondary verification aid. It must not be treated as the sole safety approval mechanism in hazardous industrial environments.*

---

## 📝 License
Distributed under the MIT License. See `LICENSE` for more information.


## 📸 Project Screenshots

### Admin Dashboard
![Admin Dashboard](images/admin_dashboard.png)

### Worker Dashboard
![Worker Dashboard](images/worker_dashboard.png)
