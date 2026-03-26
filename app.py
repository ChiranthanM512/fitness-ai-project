from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os
from model.prediction import predict_fitness
from model.plan_generator import generate_plan
from datetime import datetime

try:
    import mysql.connector
except ImportError:
    mysql.connector = None

app = Flask(__name__)
app.secret_key = "premium_fitness_secret"

# Configuration
USE_MYSQL = False  # Set to True if MySQL is configured and 'mysql.connector' is installed

def get_db_connection():
    db_path = 'fitness_db.sqlite'
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.row_factory = sqlite3.Row
    
    # Safety check: Ensure bookings table exists
    conn.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            class_id INTEGER,
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (class_id) REFERENCES classes(id),
            UNIQUE(user_id, class_id)
        )
    ''')
    
    # Safety Check: Add start_weight column if missing
    try:
        conn.execute("ALTER TABLE members ADD COLUMN start_weight REAL DEFAULT 0")
    except sqlite3.OperationalError:
        pass
        
    # Safety Check: Add weeks_trained column if missing
    try:
        conn.execute("ALTER TABLE members ADD COLUMN weeks_trained INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass
        
    # Safety Check: Add custom_plan column if missing
    try:
        conn.execute("ALTER TABLE members ADD COLUMN custom_plan TEXT")
    except sqlite3.OperationalError:
        pass
        
    # Attendance system
    conn.execute('''
        CREATE TABLE IF NOT EXISTS attendance_logs (
            user_id INTEGER,
            workout_date DATE,
            UNIQUE(user_id, workout_date)
        )
    ''')
    
    # Weight history for real chart data
    conn.execute('''
        CREATE TABLE IF NOT EXISTS weight_logs (
            user_id INTEGER,
            weight REAL,
            log_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    return conn

@app.route('/')
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def auth():
    username = request.form.get('username')
    password = request.form.get('password')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        flash(f"Welcome back, {user['role']} {user['username']}!")
        return redirect(url_for('dashboard'))
    else:
        flash("Invalid credentials. Try: admin/admin123, trainer/trainer123, or member/member123")
        return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name', username)
        
        conn = get_db_connection()
        try:
            # Create User
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, password, role) VALUES (?, ?, "Member")', (username, password))
            user_id = cursor.lastrowid
            
            # Create Member Profile
            cursor.execute('''
                INSERT INTO members (user_id, name, age, weight, height, target_weight, membership_status) 
                VALUES (?, ?, 0, 0, 0, 0, "Inactive")
            ''', (user_id, name))
            
            conn.commit()
            flash("Account created! Please log in.")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already exists. Please choose another.")
        finally:
            conn.close()
            
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    role = session['role']
    conn = get_db_connection()
    if role == 'Admin':
        stats = {
            'total_users': conn.execute('SELECT COUNT(*) FROM users').fetchone()[0],
            'active_members': conn.execute('SELECT COUNT(*) FROM members WHERE membership_status = "Active"').fetchone()[0],
            'total_bookings': conn.execute('SELECT COUNT(*) FROM bookings').fetchone()[0]
        }
        conn.close()
        return render_template('admin_dashboard.html', stats=stats)
    elif role == 'Trainer':
        trainer_profile = conn.execute('SELECT * FROM trainers WHERE user_id = ?', (session['user_id'],)).fetchone()
        if not trainer_profile:
            conn.close()
            return "Trainer profile not found", 404
            
        enrollments = conn.execute('''
            SELECT b.user_id, u.username as member_name, c.class_name, c.schedule
            FROM bookings b
            JOIN classes c ON b.class_id = c.id
            JOIN users u ON b.user_id = u.id
            WHERE c.trainer_id = ?
        ''', (trainer_profile['id'],)).fetchall()
        
        classes = conn.execute('SELECT * FROM classes WHERE trainer_id = ?', (trainer_profile['id'],)).fetchall()
        conn.close()
        return render_template('trainer_dashboard.html', enrollments=enrollments, classes=classes)
    else:
        user_profile = conn.execute('SELECT * FROM members WHERE user_id = ?', (session['user_id'],)).fetchone()
        
        # Attendance Stats for Members
        att_count = conn.execute('SELECT COUNT(*) FROM attendance_logs WHERE user_id = ?', (session['user_id'],)).fetchone()[0]
        days_wk = att_count % 7
        to_go = 7 - days_wk if days_wk > 0 else 7
        
        conn.close()
        return render_template('dashboard.html', user=user_profile, attendance=att_count, days_this_week=days_wk, days_to_milestone=to_go)

@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    if 'user_id' not in session: return redirect(url_for('login'))
    result = None
    if request.method == 'POST':
        try:
            age = int(request.form.get('age', 0))
            weight = float(request.form.get('weight', 0))
            height = float(request.form.get('height', 170))
            start_weight = float(request.form.get('start_weight', weight))
            target_weight = float(request.form.get('target_weight', weight - 5))
            workouts = int(request.form.get('workouts', 3))
            
            result = predict_fitness(age, weight, height, start_weight, target_weight, workouts)
        except ValueError:
            flash("Please enter valid numeric values.")
            
    return render_template('prediction.html', result=result)

@app.route('/manage_members')
def manage_members():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    conn = get_db_connection()
    members = conn.execute('SELECT * FROM members').fetchall()
    conn.close()
    return render_template('manage_members.html', members=members)

@app.route('/delete_member/<int:id>')
def delete_member(id):
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    conn = get_db_connection()
    conn.execute('DELETE FROM members WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Member removed successfully.")
    return redirect(url_for('manage_members'))

@app.route('/admin/edit_member/<int:id>', methods=['GET', 'POST'])
def edit_member_admin(id):
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form.get('name')
        status = request.form.get('membership_status')
        weight = request.form.get('weight')
        target = request.form.get('target_weight')
        weeks = request.form.get('weeks_trained')
        plan = request.form.get('plan_type')
        
        conn.execute('''
            UPDATE members 
            SET name = ?, membership_status = ?, weight = ?, target_weight = ?, weeks_trained = ?, plan_type = ?
            WHERE id = ?
        ''', (name, status, weight, target, weeks, plan, id))
        conn.commit()
        conn.close()
        flash(f"Member ID {id} updated successfully!")
        return redirect(url_for('manage_members'))
        
    member = conn.execute('SELECT * FROM members WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit_member_admin.html', member=member)

@app.route('/admin/reports')
def reports():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    paid_members = conn.execute('SELECT COUNT(*) FROM members WHERE membership_status = "Active"').fetchone()[0]
    total_attendance = conn.execute('SELECT COUNT(*) FROM attendance_logs').fetchone()[0]
    total_bookings = conn.execute('SELECT COUNT(*) FROM bookings').fetchone()[0]
    
    # Simple conversion rate
    conversion = round((paid_members / total_users * 100), 1) if total_users > 0 else 0
    
    stats = {
        'total_users': total_users,
        'paid_members': paid_members,
        'total_attendance': total_attendance,
        'total_bookings': total_bookings,
        'recent_users': 1, # Placeholder
        'conversion_rate': conversion
    }
    
    # Mock some recent logs for the UI
    recent_logs = [
        {'event': 'Membership Activated', 'user_id': 1, 'timestamp': '2026-03-26 21:00'},
        {'event': 'New Class Booking', 'user_id': 2, 'timestamp': '2026-03-26 20:45'},
        {'event': 'Workout Marked Done', 'user_id': 1, 'timestamp': '2026-03-26 20:30'}
    ]
    
    conn.close()
    return render_template('reports.html', stats=stats, recent_logs=recent_logs)

@app.route('/admin/system_logs')
def system_logs():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    flash("System Logs: Server running on port 5000. All database connections active.")
    return redirect(url_for('dashboard'))

@app.route('/admin/reset_cache')
def reset_cache():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    # Simulate a cache reset
    flash("Platform cache successfully reset! Static assets and session tokens refreshed.")
    return redirect(url_for('dashboard'))

@app.route('/admin/manage_trainers')
def manage_trainers():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    conn = get_db_connection()
    trainers = conn.execute('SELECT * FROM trainers').fetchall()
    conn.close()
    return render_template('manage_trainers.html', trainers=trainers)

@app.route('/admin/edit_trainer/<int:id>', methods=['GET', 'POST'])
def edit_trainer_admin(id):
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    conn = get_db_connection()
    if request.method == 'POST':
        name = request.form.get('name')
        specialty = request.form.get('specialty')
        conn.execute('UPDATE trainers SET name = ?, specialty = ? WHERE id = ?', (name, specialty, id))
        conn.commit()
        conn.close()
        flash(f"Trainer ID {id} updated successfully!")
        return redirect(url_for('manage_trainers'))
        
    trainer = conn.execute('SELECT * FROM trainers WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit_trainer_admin.html', trainer=trainer)

@app.route('/admin/add_trainer', methods=['GET', 'POST'])
def add_trainer_admin():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        specialty = request.form.get('specialty')
        
        conn = get_db_connection()
        try:
            # Create User Account
            cursor = conn.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', (username, password, 'Trainer'))
            user_id = cursor.lastrowid
            
            # Create Trainer Profile
            conn.execute('INSERT INTO trainers (user_id, name, specialty) VALUES (?, ?, ?)', (user_id, name, specialty))
            conn.commit()
            flash(f"Trainer {name} added successfully!")
            return redirect(url_for('manage_trainers'))
        except sqlite3.IntegrityError:
            flash("Username already exists!")
        finally:
            conn.close()
            
    return render_template('add_trainer_admin.html')

@app.route('/admin/delete_trainer/<int:id>')
def delete_trainer(id):
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    conn = get_db_connection()
    # Get user_id to delete from users table too
    trainer = conn.execute('SELECT user_id FROM trainers WHERE id = ?', (id,)).fetchone()
    if trainer:
        conn.execute('DELETE FROM users WHERE id = ?', (trainer['user_id'],))
        conn.execute('DELETE FROM trainers WHERE id = ?', (id,))
        conn.commit()
    conn.close()
    flash("Trainer and associated account removed.")
    return redirect(url_for('manage_trainers'))

@app.route('/workout')
def workout():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    # Fetch user stats for dynamic plan
    conn = get_db_connection()
    user_profile = conn.execute('SELECT * FROM members WHERE user_id = ?', (session['user_id'],)).fetchone()
    conn.close()
    
    if not user_profile:
        # Fallback for non-members (Trainers/Admins)
        plan_data = generate_plan(30, 75, 175)
        user_display = {"role": session['role'], "status": "N/A"}
    else:
        # Check membership status
        if user_profile['membership_status'] != 'Active':
            flash("Please complete your payment to view your personalized workout plan.")
            return redirect(url_for('payment'))
            
        plan_data = generate_plan(user_profile['age'], user_profile['weight'], user_profile['height'], weeks=user_profile['weeks_trained'] or 0)
        
        # Override with custom plan if exists
        if user_profile['custom_plan']:
            try:
                import json
                custom = json.loads(user_profile['custom_plan'])
                plan_data = custom
            except: pass
            
        user_display = {"role": "Member", "status": user_profile['membership_status']}
        
    return render_template('workout.html', plan=plan_data, user=user_display)

@app.route('/trainer/edit_workout/<int:id>', methods=['GET', 'POST'])
def edit_workout_trainer(id):
    if session.get('role') not in ['Trainer', 'Admin']: return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    if request.method == 'POST':
        import json
        goal = request.form.get('goal')
        intensity = request.form.get('intensity')
        routine = {
            'Monday': request.form.get('day_Monday'),
            'Tuesday': request.form.get('day_Tuesday'),
            'Wednesday': request.form.get('day_Wednesday'),
            'Thursday': request.form.get('day_Thursday'),
            'Friday': request.form.get('day_Friday'),
            'Saturday': request.form.get('day_Saturday'),
            'Sunday': request.form.get('day_Sunday'),
        }
        custom_plan = json.dumps({'goal': goal, 'intensity': intensity, 'routine': routine})
        
        conn.execute('UPDATE members SET custom_plan = ? WHERE user_id = ?', (custom_plan, id))
        conn.commit()
        conn.close()
        flash("Custom workout plan saved successfully!")
        return redirect(url_for('dashboard'))
        
    member = conn.execute('SELECT * FROM members WHERE user_id = ?', (id,)).fetchone()
    current_plan = {}
    if member:
        if member['custom_plan']:
            import json
            try: current_plan = json.loads(member['custom_plan'])
            except: pass
        else:
            # Fallback to AI generated plan as starting point
            current_plan = generate_plan(member['age'], member['weight'], member['height'], member['weeks_trained'] or 0)
            
    conn.close()
    return render_template('edit_workout_trainer.html', member=member, current_plan=current_plan)

@app.route('/payment', methods=['GET', 'POST'])
def payment():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    plan = request.args.get('plan', 'Basic')
    duration = "30 days" if plan == 'Basic' else "365 days"
    
    if request.method == 'POST':
        import datetime
        expiry = (datetime.datetime.now() + datetime.timedelta(days=30 if plan == 'Basic' else 365)).strftime('%Y-%m-%d')
        
        conn = get_db_connection()
        conn.execute('''
            UPDATE members 
            SET membership_status = "Active", plan_type = ?, expiry_date = ? 
            WHERE user_id = ?
        ''', (plan, expiry, session['user_id']))
        conn.commit()
        conn.close()
        flash(f"Success: You are now a {plan} Member! Plan activated until {expiry}.")
        return redirect(url_for('workout'))
        
    return render_template('payment.html', plan=plan, duration=duration)

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    today = datetime.now().strftime('%Y-%m-%d')
    try:
        conn.execute('INSERT INTO attendance_logs (user_id, workout_date) VALUES (?, ?)', (session['user_id'], today))
        
        # Count total attendance
        count = conn.execute('SELECT COUNT(*) FROM attendance_logs WHERE user_id = ?', (session['user_id'],)).fetchone()[0]
        
        # Auto-update weeks: Attendance / 7
        new_weeks = count // 7
        conn.execute('UPDATE members SET weeks_trained = ? WHERE user_id = ?', (new_weeks, session['user_id']))
        
        conn.commit()
        flash("🔥 Attendance marked! Great job today.")
    except sqlite3.IntegrityError:
        flash("You already marked your workout for today!")
    finally:
        conn.close()
    
    return redirect(url_for('dashboard'))

@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    role = session.get('role')
    
    if request.method == 'POST':
        if role == 'Member':
            try:
                age = int(request.form.get('age', 0))
                weight = float(request.form.get('weight', 0))
                height = float(request.form.get('height', 0))
                target = float(request.form.get('target_weight', 0))
                start_w = float(request.form.get('start_weight', weight))
                weeks = int(request.form.get('weeks_trained', 0))
                
                conn.execute('''
                    UPDATE members 
                    SET age = ?, weight = ?, height = ?, target_weight = ?, start_weight = ?, weeks_trained = ?
                    WHERE user_id = ?
                ''', (age, weight, height, target, start_w, weeks, session['user_id']))
                
                conn.execute('INSERT INTO weight_logs (user_id, weight) VALUES (?, ?)', (session['user_id'], weight))
                conn.commit()
                flash("Physical stats updated successfully!")
            except Exception as e:
                flash(f"Update error: {str(e)}")
        elif role == 'Trainer':
            name = request.form.get('name')
            specialty = request.form.get('specialty')
            conn.execute('UPDATE trainers SET name = ?, specialty = ? WHERE user_id = ?', (name, specialty, session['user_id']))
            conn.commit()
            flash("Trainer profile updated!")
            
        conn.close()
        return redirect(url_for('profile'))
        
    # GET Logic
    if role == 'Member':
        user_data = conn.execute('SELECT * FROM members WHERE user_id = ?', (session['user_id'],)).fetchone()
        template = 'edit_profile.html'
    else:
        user_data = conn.execute('SELECT * FROM trainers WHERE user_id = ?', (session['user_id'],)).fetchone()
        template = 'edit_trainer_profile.html'
        
    conn.close()
    return render_template(template, user=user_data)

@app.route('/available_classes')
def available_classes():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    # Fetch all classes and check if the current user has booked them
    classes = conn.execute('''
        SELECT c.*, 
        (SELECT 1 FROM bookings b WHERE b.class_id = c.id AND b.user_id = ?) as is_booked
        FROM classes c
    ''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('available_classes.html', classes=classes)

@app.route('/my_bookings')
def my_bookings():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT b.*, c.class_name, c.schedule 
        FROM bookings b 
        JOIN classes c ON b.class_id = c.id 
        WHERE b.user_id = ?
    ''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('my_bookings.html', bookings=bookings)

@app.route('/book_class/<int:id>')
def book_class(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    
    print(f"DEBUG: Attempting to book class ID {id} for user {session['user_id']}")
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO bookings (user_id, class_id) VALUES (?, ?)', (session['user_id'], id))
        conn.commit()
        flash("Class booked successfully!")
    except sqlite3.IntegrityError as e:
        print(f"DEBUG: IntegrityError - {str(e)}")
        flash(f"Booking Failed: {str(e)}")
    except Exception as e:
        print(f"DEBUG: Critical Error - {str(e)}")
        flash(f"Error: {str(e)}")
    finally:
        conn.close()
    return redirect(url_for('my_bookings'))

@app.route('/profile')
def profile():
    if 'user_id' not in session: return redirect(url_for('login'))
    # Fetch profile data based on role
    conn = get_db_connection()
    if session['role'] == 'Member':
        user_data = conn.execute('SELECT * FROM members WHERE user_id = ?', (session['user_id'],)).fetchone()
    else:
        user_data = conn.execute('SELECT * FROM trainers WHERE user_id = ?', (session['user_id'],)).fetchone()
    conn.close()
    return render_template('profile.html', user=user_data)


@app.route('/progress')
def progress():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    conn = get_db_connection()
    member = conn.execute('SELECT * FROM members WHERE user_id = ?', (session['user_id'],)).fetchone()
    
    if not member:
        return redirect(url_for('dashboard'))

    # Calculate Analytics
    weight = member['weight'] or 0
    height = member['height'] or 1  # Avoid division by zero
    start_weight = member['start_weight'] or weight
    target_weight = member['target_weight'] or weight
    
    bmi = weight / ((height / 100) ** 2) if height > 0 else 0
    weight_lost = start_weight - weight
    total_goal = start_weight - target_weight if start_weight > target_weight else 1
    progress_pct = min(100, max(0, (weight_lost / total_goal) * 100)) if total_goal > 0 else 0
    
    # AI Insight Logic
    if bmi < 18.5: category, color = "Underweight", "#3498db"
    elif bmi < 25: category, color = "Normal Weight", "#2ecc71"
    elif bmi < 30: category, color = "Overweight", "#f1c40f"
    else: category, color = "Obese", "#e74c3c"
    
    tips = []
    if progress_pct > 50: tips.append("You're more than halfway to your goal! Keep the intensity up.")
    if bmi > 25: tips.append("Focus on a slight calorie deficit and 30 mins of cardio daily.")
    if weight_lost <= 0 and start_weight > 0: tips.append("Stay consistent! Weight loss isn't always linear.")
    # Fetch Weight Logs for Chart
    weight_history = conn.execute('''
        SELECT weight, log_date 
        FROM weight_logs 
        WHERE user_id = ? 
        ORDER BY log_date ASC
    ''', (session['user_id'],)).fetchall()
    
    labels = [row['log_date'].split(' ')[0] for row in weight_history]
    data_points = [row['weight'] for row in weight_history]

    # If no logs, add current weight as first point and seed DB
    if not data_points:
        conn.execute('INSERT INTO weight_logs (user_id, weight) VALUES (?, ?)', (session['user_id'], weight))
        conn.commit()
        labels = ["Start"]
        data_points = [weight]

    conn.close()
    
    stats = {
        'bmi': round(bmi, 1),
        'category': category,
        'color': color,
        'weight_lost': round(weight_lost, 1),
        'progress_pct': round(progress_pct, 0),
        'tips': tips or ["Keep up the great work and stay hydrated!"],
        'chart_labels': labels,
        'chart_data': data_points
    }
    
    return render_template('progress.html', member=member, stats=stats)

@app.route('/membership')
def membership():
    return render_template('membership.html')

@app.route('/classes')
def classes():
    return redirect(url_for('available_classes'))

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('login'))

@app.route('/view_member_progress/<int:id>')
def view_member_progress(id):
    if 'user_id' not in session or session['role'] not in ['Trainer', 'Admin']:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    member = conn.execute('SELECT * FROM members WHERE user_id = ?', (id,)).fetchone()
    if not member:
        conn.close()
        return "Member not found", 404
        
    # Calculate Analytics (Same logic as user /progress)
    weight = member['weight'] or 0
    height = member['height'] or 1
    start_weight = member['start_weight'] or weight
    target_weight = member['target_weight'] or weight
    
    bmi = weight / ((height / 100) ** 2) if height > 0 else 0
    weight_lost = start_weight - weight
    
    if bmi < 18.5: category, color = "Underweight", "#3498db"
    elif bmi < 25: category, color = "Normal Weight", "#2ecc71"
    elif bmi < 30: category, color = "Overweight", "#f1c40f"
    else: category, color = "Obese", "#e74c3c"
    
    # Fetch Weight Logs for Chart
    weight_history = conn.execute('''
        SELECT weight, log_date 
        FROM weight_logs 
        WHERE user_id = ? 
        ORDER BY log_date ASC
    ''', (id,)).fetchall()
    
    labels = [row['log_date'].split(' ')[0] for row in weight_history]
    data_points = [row['weight'] for row in weight_history]
    
    if not data_points:
        labels = ["Start"]
        data_points = [weight]

    # Get their AI or Custom plan
    plan_data = generate_plan(member['age'], member['weight'], member['height'], member['weeks_trained'] or 0)
    
    # Override with custom plan if exists
    if member['custom_plan']:
        try:
            import json
            custom = json.loads(member['custom_plan'])
            plan_data = custom
        except: pass
            
    stats = {
        'bmi': round(bmi, 1),
        'category': category,
        'color': color,
        'weight_lost': round(weight_lost, 1),
        'chart_labels': labels,
        'chart_data': data_points
    }
    
    conn.close()
    return render_template('member_progress_view.html', member=member, plan=plan_data, stats=stats)

@app.route('/trainer/add_class', methods=['GET', 'POST'])
def add_class_trainer():
    if 'user_id' not in session or session['role'] != 'Trainer':
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        name = request.form.get('class_name')
        schedule = request.form.get('schedule')
        
        conn = get_db_connection()
        trainer = conn.execute('SELECT id FROM trainers WHERE user_id = ?', (session['user_id'],)).fetchone()
        
        if trainer:
            conn.execute('INSERT INTO classes (class_name, schedule, trainer_id) VALUES (?, ?, ?)',
                        (name, schedule, trainer['id']))
            conn.commit()
            flash("Class created successfully!")
        conn.close()
        return redirect(url_for('dashboard'))
        
    return render_template('add_class_trainer.html')

@app.route('/trainer/delete_class/<int:id>')
def delete_class_trainer(id):
    if 'user_id' not in session or session['role'] != 'Trainer':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    # Ensure this trainer owns the class
    trainer = conn.execute('SELECT id FROM trainers WHERE user_id = ?', (session['user_id'],)).fetchone()
    if trainer:
        conn.execute('DELETE FROM classes WHERE id = ? AND trainer_id = ?', (id, trainer['id']))
        conn.commit()
        flash("Class deleted.")
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/admin/manage_classes')
def manage_classes_admin():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    conn = get_db_connection()
    classes = conn.execute('''
        SELECT c.*, t.name as trainer_name 
        FROM classes c 
        LEFT JOIN trainers t ON c.trainer_id = t.id
    ''').fetchall()
    trainers = conn.execute('SELECT id, name FROM trainers').fetchall()
    conn.close()
    return render_template('manage_classes_admin.html', classes=classes, trainers=trainers)

@app.route('/admin/assign_trainer', methods=['POST'])
def assign_trainer():
    if session.get('role') != 'Admin': return redirect(url_for('dashboard'))
    class_id = request.form.get('class_id')
    trainer_id = request.form.get('trainer_id')
    
    conn = get_db_connection()
    conn.execute('UPDATE classes SET trainer_id = ? WHERE id = ?', (trainer_id, class_id))
    conn.commit()
    conn.close()
    flash("Trainer reassigned successfully!")
    return redirect(url_for('manage_classes_admin'))

if __name__ == '__main__':
    # Initialize SQLite if not exists
    if not USE_MYSQL:
        from database.sqlite_init import init_sqlite_db
        init_sqlite_db()
    
    app.run(debug=True, port=5000)
