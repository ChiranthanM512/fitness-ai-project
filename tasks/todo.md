# Project Todo

## Phase 1: Foundation & Core Modules
- [x] Setup virtual environment and install dependencies
- [x] Initialize directory structure
- [x] Implement AI models (`model/prediction.py`, `model/plan_generator.py`)
- [x] Create Database schema (`database/schema.sql`)
- [x] Setup Flask backend (`app.py`)

## Phase 2: Frontend Implementation
- [x] Create base CSS (`static/css/style.css`)
- [x] Create HTML templates (`login.html`, `dashboard.html`, etc.)

## Phase 3: Integration & Testing
- [x] Initialize local database (SQLite fallback)
- [x] Verify AI model integration
- [x] Test user flow (Login -> Dashboard -> Prediction)

## Phase 4: Role-Based Access Control (RBAC)
- [x] Update database schema (users table with roles)
- [x] Implement Session-based authentication in `app.py`
- [x] Create role-specific dashboards (Admin, Trainer, Member)
- [x] Add Admin management features (Modify/Remove members)

## Phase 5: Enhanced AI Prediction
- [x] Update `model/prediction.py` with expanded inputs (height, starting/target weight, workout frequency)
- [x] Implement weight loss/gain prediction logic
- [x] Update `prediction.html` with the new multi-input form
- [x] Verify prediction accuracy with sample data

## Phase 6: Dynamic Workout Generator
- [x] Update `model/plan_generator.py` to accept age, weight, and height
- [x] Implement logic for 'bulking', 'cutting', or 'maintenance' plans
- [x] Integrate dynamic plan with the `/workout` route
- [x] Display 'Member' and 'Status' on the Workout Plan page

## Phase 7: Class Booking System
- [x] Update DB Schema (Add `bookings` table)
- [x] Implement `/book_class` route (Handle availability and status)
- [x] Create `templates/available_classes.html` and `templates/my_bookings.html`
- [x] Update Trainer view to see booked classes

## Phase 9: Payment & Membership Activation
- [x] Update `membership_status` default to `Inactive`
- [x] Implement `/payment` route and `payment.html` template
- [x] Update `/workout` to require active membership
- [x] Display "You are member" after successful payment

## Phase 10: Booking UI Polish
- [x] Show 'Booked' status instead of button on `available_classes.html`
- [x] Keep 'Book Now' only for unbooked sessions

## Phase 11: Membership Plans & Management
- [x] Update DB Schema (`plan_type`, `expiry_date`)
- [x] Update `/membership` to handle plan selection
- [x] Implement plan-specific durations in `/payment`
- [x] Show "Active Member" badge on main dashboard

## Phase 12: Edit Profile
- [x] Create `/edit_profile` route and form
- [x] Implement profile update logic in DB
- [x] Verify AI plan updates after physical stat changes

## Phase 13: Trainer & Admin Integration
- [x] Debug and verify Member Booking flow (Add error logging)
- [x] Update Trainer Dashboard: List members booked for classes
- [x] Create "Member Progress" view for Trainers/Admins
- [x] Update Admin Dashboard: Global booking and membership stats

## Phase 14: Member Registration (Signup)
- [x] Implement `GET /signup` and `POST /signup` in `app.py`
- [x] Create `templates/signup.html` with premium UI
- [x] Link Signup from Login page
- [x] Automatically initialize `members` profile on account creation

## Phase 15: Enhanced Progress Analytics
- [x] Update `/progress` route to fetch real member data
- [x] Implement BMI Gauge/Category visualization
- [x] Add Weight Loss Delta calculation (Start vs Current)
- [x] Integrate AI-generated "Progress Tips"
- [x] Polish `progress.html` with modern Chart.js styles

## Phase 16: Training Metrics & Manual History
- [x] Add `weeks_trained` and `start_weight` support to DB & App
- [x] Update Edit Profile to allow manual entry of training duration
- [x] Display "Weeks Trained" badge on Progress dashboard
- [x] Fix Start Weight display logic (ensure it's not 0.0kg by default)

## Phase 17: Progressive Intensity Workout Generation
- [x] Update `generate_plan` in `plan_generator.py` to accept `weeks_trained`
- [x] Implement Beginner vs Advanced logic (Intensity scaling)
- [x] Incorporate Weight-based volume adjustments
- [x] Update `/workout` route in `app.py` to use multi-factor generation

## Phase 18: Automated Attendance & Real Progress Tracking
- [ ] Implement `attendance_logs` table (Track daily workout completion)
- [ ] Implement `weight_logs` table (Track historical weight entries)
- [ ] Add "Mark Attendance" button on Dashboard/Workouts
- [ ] Logic: Auto-calculate `weeks_trained` (Attendance / 7)
- [x] Update `progress.html` chart to pull from `weight_logs` (Remove mock data)
- [x] Ensure manual override for `weeks_trained` in Profile editor still works

## Phase 19: Attendance Counter & UI Display
- [ ] Add `attendance_count` query to Dashboard route
- [ ] Calculate "Days until next Week" (Attendance % 7)
- [ ] Add modern "Streak" or "Total Activity" card to Dashboard
- [x] Add visual progress ring or badge for attendance

## Phase 20: Admin Dashboard & Reports Fix
- [ ] Implement Admin Member Editing (`edit_member` route)
- [ ] Fix Admin Quick Actions (Logs, Cache Reset logic)
- [ ] Create `reports.html` and implementation route
- [x] Add Membership Growth & Booking Statistics to Reports

## Phase 21: Admin Trainer Management
- [ ] Implement `manage_trainers` route
- [ ] Implement `edit_trainer_admin` route & template
- [ ] Implement `delete_trainer` route
- [x] Update Admin sidebars to include "Manage Trainers"

- [x] Update `member_progress_view.html` for full analytics

## Phase 23: Trainer Profile Management
- [ ] Implement `edit_profile` POST logic for Trainers
- [ ] Create `edit_trainer_profile.html` or update `edit_profile.html`
- [ ] Ensure Trainer Dashboard links to Profile Edit

## Result
- Full project structure implemented.
- AI logic verified.
- Premium UI integrated.
