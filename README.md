# AI-Enabled Personalized Fitness & Progress Prediction System

A full-stack fitness management platform featuring AI-driven workout generation, weight loss prediction, and a comprehensive class booking system with Role-Based Access Control (RBAC).

## 🚀 Features

- **AI Prediction**: Personalized weight loss and BMI analysis based on age, weight, height, and goals.
- **Dynamic Workout Generator**: Tailor-made weekly routines that adapt to your physical stats.
- **Class Booking**: Browse available sessions and manage your personal fitness schedule.
- **Role-Based Dashboards**: Strict feature isolation for Members, Trainers, and Admins.
- **Progress Tracking**: Interactive data visualization using Chart.js.

## 🛠️ Tech Stack

- **Backend**: Python (Flask)
- **AI/ML**: Scikit-Learn (Decision Tree) & Custom Regression Logic
- **Database**: SQLite (Auto-initializing for demo) / MySQL support
- **Frontend**: Vanilla HTML5, CSS3 (Premium Dark Theme), JavaScript

## 📦 Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd fitness_project
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the system**:
   Open your browser and go to `http://127.0.0.1:5000`

## 🔑 Demo Credentials

Use the following accounts to test the different role-based views:

| Role    | Username | Password   | Features |
|---------|----------|------------|----------|
| **Admin**   | `admin`    | `admin123`   | User Management (Modify/Remove Members) |
| **Trainer** | `trainer`  | `trainer123` | Class Hub & Trainee Overviews |
| **Member**  | `member`   | `member123` | AI Predictions, Workouts, & Class Booking |

## 📁 Project Structure

```text
fitness_project/
├── app.py                  # Main Flask application
├── model/                  # AI & Logic models
│   ├── prediction.py       # Fitness & Weight Loss logic
│   └── plan_generator.py   # Dynamic workout logic
├── templates/              # HTML UI Templates
├── static/                 # CSS & Dashboard Assets
├── database/               # SQL Scripts & Initializers
├── tasks/                  # Project Todo & Lessons Learned
└── requirements.txt        # Backend dependencies
```

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.
