# Smart PPE – AI-Based Worker Safety Monitoring System

A smart web application that improves worker safety in industrial environments by detecting personal protective equipment (PPE) using AI-powered computer vision.

## Project Overview

**Goal:** Prevent workplace accidents by identifying missing PPE before workers enter industrial environments.

**Target Industries:** Coal mines, factories, construction sites, chemical industries, and other workplaces.

## How It Works

1. **Admin** registers workers and assigns job roles
2. System identifies PPE requirements for each role
3. Worker stands in front of camera/scanning station
4. AI-based computer vision scans and detects available safety equipment
5. System compares detected equipment vs. required PPE checklist
6. Missing equipment triggers alerts to supervisor
7. All required PPE detected → "Safety Check Passed" message

## PPE Equipment Detected

- Safety Helmet
- Safety Gloves
- Safety Goggles
- Face Mask / Respirator
- Reflective Safety Vest
- Safety Shoes

## Technology Stack

- **Frontend:** HTML, CSS, JavaScript / React
- **Backend:** Python with Flask or FastAPI
- **AI/ML:** YOLO Object Detection
- **Computer Vision:** OpenCV
- **Database:** SQLite initially
- **Future:** Cameras, RFID and IoT sensors

## Development Phases

- **Phase 1:** Foundation – Project setup, folders, architecture, basic UI
- **Phase 2:** Application – Worker registration, login, roles, dashboard
- **Phase 3:** AI Intelligence – Camera, YOLO model, PPE detection
- **Phase 4:** Safety System – Alerts, verification, reports
- **Phase 5:** Professional Release – GitHub, deployment, documentation, hackathon PPT

## Target Outcome

Working prototype demonstrating AI can identify missing PPE and help prevent workplace accidents. System supports human verification and must not be treated as the only safety approval mechanism.

## Project Structure (Planned)

```text
smart-ppe/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
├── .gitignore              # Git ignore file
├── static/                 # Static assets
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── images/
├── templates/              # HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
├── utils/                  # Utility modules
│   ├── auth.py
│   ├── database.py
│   └── styles.py
└── docs/                   # Project documentation
    └── README.md
```

## Quick Start

```bash
# 1. Clone/install
git clone <repository>
cd smart-ppe

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py

# 5. Open browser at http://127.0.0.1:5000
```

## License

This project is for educational and research purposes. Must be used with proper safety oversight and human verification.