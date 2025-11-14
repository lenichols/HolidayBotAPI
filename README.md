# 🎄 HolidayBot Flask API

A lightweight Flask API that serves holiday-themed greetings and real-time data—perfect for frontend integrations, demos, or educational projects.

## 🚀 Features

- `/` – Returns a friendly cross-origin "Hello, cross-origin-world!" message  
- `/api/time` – Returns the current server timestamp in JSON format  
- CORS-enabled for seamless integration with frontend apps

## 🛠️ Tech Stack

- **Python 3.9+**
- **Flask** – Web framework
- **Flask-CORS** – Enables cross-origin resource sharing

## 📦 Setup & Installation

1. **Clone the repo** (or navigate to your project directory):
   ```bash
   cd holidaybotapi

2. **Create a Virtual Environment** (or navigate to your project directory):
   ```bash
   python3 -m venv .venv

3. **Activate your Virtual Environment** (or navigate to your project directory):
   ```bash
   source .venv/bin/activate

2. **Run the API** (or navigate to your project directory):
   ```bash
   python3 api.py (no need for flask run since main has been set)
