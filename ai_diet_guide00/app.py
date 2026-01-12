from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from functools import wraps
import os
import random

app = Flask(__name__)
app.secret_key = os.urandom(24)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diet_guide.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

migrate = Migrate(app, db)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    data = db.relationship('UserData', backref='user', uselist=False, cascade='all, delete-orphan')

class UserData(db.Model):
    __tablename__ = 'user_data'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    weight = db.Column(db.Float)
    height = db.Column(db.Float)
    activity_level = db.Column(db.String(20))
    goal = db.Column(db.String(20))
    dietary_pref = db.Column(db.String(20), default='balanced')
    bmi = db.Column(db.Float)
    bmr = db.Column(db.Float)
    daily_calories = db.Column(db.Float)
    fitness_goal = db.Column(db.String(50), default='general wellness')

with app.app_context():
    db.create_all()

def calculate_bmi(weight, height):
    """Calculate Body Mass Index (BMI)"""
    if height == 0:
        return 0.0
    return round(weight / ((height / 100) ** 2), 1)

def calculate_bmr(weight, height, age, gender):
    """Calculate Basal Metabolic Rate (BMR)"""
    if gender.lower() == 'male':
        return round(10 * weight + 6.25 * height - 5 * age + 5, 1)
    else:
        return round(10 * weight + 6.25 * height - 5 * age - 161, 1)

def calculate_calories(bmr, activity_level, goal):
    """Calculate daily calorie needs based on activity level and goal"""
    activity_factors = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }

    goal_factors = {
        'lose_weight': 0.85,
        'maintain_weight': 1.0,
        'gain_weight': 1.15
    }

    calories = bmr * activity_factors.get(activity_level, 1.2)

    normalized_goal = goal.lower().replace(' ', '_')
    return round(calories * goal_factors.get(normalized_goal, 1.0))

def generate_recommendations(calories, dietary_pref, goal):
    """Generate personalized meal recommendations with a focus on fully Indian meals."""

    # Expanded Indian meal database
    # Calorie/macro values are still rough estimates and should be refined for a real app
    indian_meals_db = {
        'vegetarian': {
            'breakfast': [
                {'name': 'Idli (2) with Sambar & Chutney', 'calories': 300, 'protein': 8, 'carbs': 60, 'fat': 4},
                {'name': 'Poha (1 bowl) with Peanuts & Veggies', 'calories': 250, 'protein': 5, 'carbs': 45, 'fat': 6},
                {'name': 'Upma (1 bowl) with Green Peas', 'calories': 280, 'protein': 6, 'carbs': 50, 'fat': 7},
                {'name': 'Besan Cheela (1 large) with Curd', 'calories': 320, 'protein': 12, 'carbs': 40, 'fat': 10},
                {'name': 'Masala Dosa (1) with Sambar & Chutney', 'calories': 400, 'protein': 10, 'carbs': 70, 'fat': 10},
                {'name': 'Paneer Bhurji (1 bowl) with 1 Whole Wheat Toast', 'calories': 380, 'protein': 18, 'carbs': 30, 'fat': 20}
            ],
            'lunch': [
                {'name': 'Dal Makhani (1 bowl), 2 Tandoori Roti, Salad', 'calories': 600, 'protein': 20, 'carbs': 80, 'fat': 25},
                {'name': 'Vegetable Biryani (1 plate) with Raita', 'calories': 550, 'protein': 15, 'carbs': 75, 'fat': 20},
                {'name': 'Palak Paneer (1 bowl), 2 Missi Roti, Cucumber Salad', 'calories': 500, 'protein': 22, 'carbs': 60, 'fat': 22},
                {'name': 'Mixed Vegetable Curry (1 bowl) with Brown Rice (1 cup)', 'calories': 450, 'protein': 12, 'carbs': 65, 'fat': 15},
                {'name': 'Chole (1 bowl) with 1 Laccha Paratha', 'calories': 650, 'protein': 20, 'carbs': 85, 'fat': 28},
                {'name': 'Soya Chaap Masala (1 bowl) with 2 Rotis', 'calories': 520, 'protein': 28, 'carbs': 55, 'fat': 20}
            ],
            'dinner': [
                {'name': 'Lauki (bottle gourd) Sabzi (1 bowl) with 2 Rotis', 'calories': 400, 'protein': 10, 'carbs': 60, 'fat': 10},
                {'name': 'Moong Dal (1 bowl) with Jeera Rice (1 cup) & Stir-fried Bhindi', 'calories': 420, 'protein': 15, 'carbs': 60, 'fat': 12},
                {'name': 'Vegetable Pulao (1 plate) with Curd', 'calories': 480, 'protein': 14, 'carbs': 70, 'fat': 15},
                {'name': 'Baingan Bharta (1 bowl) with 1 Multigrain Roti', 'calories': 450, 'protein': 10, 'carbs': 50, 'fat': 20},
                {'name': 'Dahi Kadhi (1 bowl) with Brown Rice', 'calories': 380, 'protein': 12, 'carbs': 55, 'fat': 10}
            ]
        },
        'keto': { # Indian Keto adaptation - focuses on low-carb Indian ingredients
            'breakfast': [
                {'name': 'Anda Bhurji (3 eggs) with Green Chillies & Coriander', 'calories': 450, 'protein': 20, 'carbs': 8, 'fat': 35},
                {'name': 'Paneer Scramble (100g) with Spinach & Bell Peppers', 'calories': 400, 'protein': 22, 'carbs': 10, 'fat': 30},
                {'name': 'Keto Masala Omelette (2 eggs) with Cheese', 'calories': 380, 'protein': 18, 'carbs': 7, 'fat': 30},
                {'name': 'Bulletproof Coffee with Ghee', 'calories': 300, 'protein': 2, 'carbs': 1, 'fat': 32}
            ],
            'lunch': [
                {'name': 'Chicken Tikka (150g) Salad with Cucumber & Onion', 'calories': 500, 'protein': 35, 'carbs': 10, 'fat': 35},
                {'name': 'Fish Curry (coconut milk base, no rice) with Cauliflower Rice', 'calories': 480, 'protein': 30, 'carbs': 12, 'fat': 30},
                {'name': 'Mutton Rogan Josh (gravy & meat, no roti) with Keto Roti (almond/coconut flour)', 'calories': 600, 'protein': 40, 'carbs': 15, 'fat': 40},
                {'name': 'Paneer Tikka (150g) with Grilled Vegetables', 'calories': 450, 'protein': 25, 'carbs': 12, 'fat': 30}
            ],
            'dinner': [
                {'name': 'Butter Chicken (gravy & meat, no roti) with Sauteed Palak', 'calories': 550, 'protein': 40, 'carbs': 10, 'fat': 38},
                {'name': 'Palak Paneer (no roti) with Cucumber & Tomato Salad', 'calories': 450, 'protein': 25, 'carbs': 15, 'fat': 30},
                {'name': 'Keema Curry (minced meat) with Green Beans', 'calories': 500, 'protein': 35, 'carbs': 12, 'fat': 32},
                {'name': 'Chicken Korma (gravy & meat) with Stir-fried Cabbage', 'calories': 530, 'protein': 38, 'carbs': 10, 'fat': 35}
            ]
        },
        'balanced': { # Includes both vegetarian and non-vegetarian Indian options
            'breakfast': [
                {'name': 'Dosa (1) with Sambar & Chutney', 'calories': 350, 'protein': 10, 'carbs': 65, 'fat': 5},
                {'name': 'Aloo Paratha (1) with Curd & Pickle', 'calories': 400, 'protein': 10, 'carbs': 60, 'fat': 15},
                {'name': 'Boiled Eggs (2) with Whole Wheat Toast (1)', 'calories': 280, 'protein': 15, 'carbs': 30, 'fat': 12},
                {'name': 'Pesarattu (moong dal dosa) with Ginger Chutney', 'calories': 320, 'protein': 14, 'carbs': 50, 'fat': 8},
                {'name': 'Oats Upma (1 bowl) with mixed vegetables', 'calories': 270, 'protein': 9, 'carbs': 45, 'fat': 6},
                {'name': 'Scrambled Eggs (2) with 1 Chapati', 'calories': 350, 'protein': 20, 'carbs': 25, 'fat': 18}
            ],
            'lunch': [
                {'name': 'Chicken Curry (1 bowl) with Rice (1 cup) & Salad', 'calories': 600, 'protein': 35, 'carbs': 70, 'fat': 20},
                {'name': 'Rajma Chawal (Kidney Beans with Rice) & Onion Salad', 'calories': 550, 'protein': 20, 'carbs': 80, 'fat': 15},
                {'name': 'Fish Fry (1 piece) with Dal (1 bowl) and 2 Chapatis', 'calories': 580, 'protein': 30, 'carbs': 65, 'fat': 22},
                {'name': 'Simple Indian Thali (Dal, Sabzi, 2 Roti, Rice)', 'calories': 650, 'protein': 25, 'carbs': 90, 'fat': 20},
                {'name': 'Egg Curry (2 eggs) with 2 Rotis', 'calories': 500, 'protein': 20, 'carbs': 60, 'fat': 22},
                {'name': 'Chicken Biryani (1 plate) with Raita', 'calories': 700, 'protein': 30, 'carbs': 80, 'fat': 30}
            ],
            'dinner': [
                {'name': 'Mixed Dal (1 bowl) with 2 Rotis', 'calories': 400, 'protein': 18, 'carbs': 55, 'fat': 10},
                {'name': 'Grilled Chicken (150g) and Steamed Veggies (Carrot, Beans)', 'calories': 480, 'protein': 30, 'carbs': 20, 'fat': 28},
                {'name': 'Egg Curry (2 eggs) with Brown Rice (1 cup)', 'calories': 450, 'protein': 20, 'carbs': 50, 'fat': 20},
                {'name': 'Paneer Bhurji (1 bowl) with Cucumber Salad', 'calories': 400, 'protein': 22, 'carbs': 15, 'fat': 25},
                {'name': 'Fish Curry (homestyle) with 1 Chapati', 'calories': 470, 'protein': 28, 'carbs': 35, 'fat': 25},
                {'name': 'Masoor Dal (1 bowl) and 2 Bajra Rotis', 'calories': 420, 'protein': 16, 'carbs': 58, 'fat': 10}
            ]
        }
    }

    # Baseline calories for average person, used for proportional scaling
    baseline_calories_for_scaling = 2000

    calorie_factor = calories / baseline_calories_for_scaling

    recommendations = []

    # Use the specific Indian meal database
    meal_plan = indian_meals_db.get(dietary_pref.lower(), indian_meals_db['balanced'])

    target_cals_per_meal = calories / 3

    for meal_type in ['breakfast', 'lunch', 'dinner']:
        eligible_meals = []
        # Filter meals that are within a reasonable range of the target calories per meal
        for meal in meal_plan[meal_type]:
            # Allow a 20% variance
            if target_cals_per_meal * 0.8 <= meal['calories'] <= target_cals_per_meal * 1.2:
                eligible_meals.append(meal)

        selected_meal = None
        if eligible_meals:
            selected_meal = random.choice(eligible_meals).copy()
        elif meal_plan[meal_type]: # If no exact match, pick a random one and scale more aggressively
            selected_meal = random.choice(meal_plan[meal_type]).copy()
        else: # Fallback if no meals are defined (shouldn't happen with this db)
            selected_meal = {'name': f'Generic Indian {meal_type}', 'calories': 1, 'protein': 0, 'carbs': 0, 'fat': 0}


        # Scale the selected meal to closer to the target calories per meal
        # Avoid division by zero if for some reason selected_meal['calories'] is 0 or not found
        scale_factor = target_cals_per_meal / selected_meal['calories'] if selected_meal['calories'] else 1

        selected_meal['calories'] = round(selected_meal['calories'] * scale_factor)
        selected_meal['protein'] = round(selected_meal['protein'] * scale_factor, 1)
        selected_meal['carbs'] = round(selected_meal['carbs'] * scale_factor, 1)
        selected_meal['fat'] = round(selected_meal['fat'] * scale_factor, 1)

        recommendations.append(selected_meal)

    return {
        'meals': recommendations,
        'total_calories': sum(meal['calories'] for meal in recommendations),
        'total_protein': round(sum(meal['protein'] for meal in recommendations), 1),
        'total_carbs': round(sum(meal['carbs'] for meal in recommendations), 1),
        'total_fat': round(sum(meal['fat'] for meal in recommendations), 1)
    }


def generate_fitness_recommendations(user_data):
    """Generate personalized fitness recommendations based on user data."""

    age = user_data.age
    activity_level = user_data.activity_level.lower()
    fitness_goal = user_data.fitness_goal.lower()

    exercises = []
    yoga = []


    if fitness_goal == 'lose weight':
        exercises.extend([
            'Engage in 150-300 minutes of moderate-intensity cardio (e.g., brisk walking, jogging, cycling) per week.',
            'Incorporate 2-3 full-body strength training sessions per week, focusing on compound movements.',
            'Consider High-Intensity Interval Training (HIIT) 1-2 times a week for calorie burning and metabolic boost.'
        ])
        yoga.extend([
            'Power Yoga or Vinyasa Flow for dynamic movement and calorie expenditure.',
            'Sun Salutations (Surya Namaskar) to build heat and stamina.',
            'Warrior Poses (Virabhadrasana) for strength, balance, and core engagement.'
        ])
    elif fitness_goal == 'gain muscle':
        exercises.extend([
            'Focus on progressive overload in strength training (3-5 times a week), targeting major muscle groups.',
            'Include compound exercises (squats, deadlifts, bench press, rows, overhead press) with heavier weights.',
            'Ensure adequate protein intake and sufficient recovery time between sessions.'
        ])
        yoga.extend([
            'Ashtanga Yoga for building strength and endurance through structured sequences.',
            'Holding poses like Chair Pose (Utkatasana) and Plank for isometric strength.',
            'Arm balances and inversions to develop upper body and core strength.'
        ])
    elif fitness_goal == 'improve flexibility':
        exercises.extend([
            'Perform daily dynamic stretches before workouts and static stretches post-workout.',
            'Incorporate Pilates or Barre exercises 2-3 times a week for core strength and flexibility.',
            'Use foam rolling or myofascial release techniques to improve muscle elasticity.'
        ])
        yoga.extend([
            'Yin Yoga or Restorative Yoga for deep stretches and relaxation.',
            'Targeted poses for hamstrings (e.g., Uttanasana), hips (e.g., Baddha Konasana), and spine (e.g., Marichyasana III).',
            'Focus on breath synchronization (Pranayama) to deepen stretches.'
        ])
    elif fitness_goal == 'improve endurance':
        exercises.extend([
            'Engage in long-distance cardio activities (e.g., running, swimming, cycling) consistently.',
            'Incorporate interval training and tempo runs to improve cardiovascular capacity.',
            'Gradually increase duration and intensity of endurance-based workouts.'
        ])
        yoga.extend([
            'Vinyasa Flow to link breath with movement, improving stamina and lung capacity.',
            'Extended standing poses like Triangle Pose (Trikonasana) and Side Angle Pose (Parsvakonasana) for endurance.',
            'Dedicated breathwork (Pranayama) practices to enhance respiratory efficiency.'
        ])
    elif fitness_goal == 'general wellness':
        exercises.extend([
            'Aim for 150 minutes of moderate-intensity aerobic activity per week (e.g., brisk walking, light cycling).',
            'Include 2 strength training sessions per week, covering all major muscle groups.',
            'Incorporate daily stretching or light yoga for flexibility and stress reduction.'
        ])
        yoga.extend([
            'Hatha Yoga or Gentle Flow for overall balance, strength, and flexibility.',
            'Basic balancing poses (e.g., Tree Pose - Vrksasana) and foundational stretches.',
            'Focus on mindfulness and relaxation techniques (e.g., Savasana).'
        ])


    if activity_level == 'sedentary':
        exercises = [e + ' (Start with shorter durations/lower intensity, gradually increasing as tolerated.)' for e in exercises]
        yoga = [y + ' (Focus on gentle movements and modifications, prioritize comfort and proper form.)' for y in yoga]
    elif activity_level == 'light':
        exercises = [e + ' (Maintain consistent effort, aim for progressive overload as strength improves.)' for e in exercises]
        yoga = [y + ' (Explore holding poses for longer durations and deeper stretches.)' for y in yoga]
    elif activity_level in ['moderate', 'active', 'very_active']:
        exercises = [e + ' (Challenge yourself with higher intensity, longer durations, or more complex movements.)' for e in exercises]
        yoga = [y + ' (Consider advanced variations and more challenging flows.)' for y in yoga]


    return {
        'exercises': random.sample(exercises, min(3, len(exercises))),
        'yoga': random.sample(yoga, min(3, len(yoga)))
    }

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    # Pass show_navbar=False to hide the navbar on the homepage
    return render_template('index.html', show_navbar=False)

@app.route('/register', methods=['GET', 'POST'])
def register():
    reg_type = request.args.get('type')
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')

        if password != confirm:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register', type=reg_type))

        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register', type=reg_type))

        user = User(name=name, email=email, password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login', type=reg_type))

    # Pass show_navbar=True for register page
    return render_template('register.html', type=reg_type, show_navbar=True)

@app.route('/login', methods=['GET', 'POST'])
def login():
    login_type = request.args.get('type')
    print(f"Login page accessed with type: {login_type}")

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['email'] = user.email

            session['initial_redirect_type'] = login_type
            flash('Login successful!', 'success')
            print(f"Login successful. Session initial_redirect_type: {session.get('initial_redirect_type')}")


            if login_type == 'fitness':
                return redirect(url_for('fitness_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
            print("Login failed.")
    # Pass show_navbar=True for login page
    return render_template('login.html', type=login_type, show_navbar=True)

@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    """Main dashboard for diet-related profile data."""
    user_data = UserData.query.filter_by(user_id=session['user_id']).first()

    if request.method == 'POST':
        # Create user_data if it doesn't exist, otherwise update
        if user_data is None:
            user_data = UserData(user_id=session['user_id'])
            db.session.add(user_data)

        age = int(request.form.get('age', 0))
        gender = request.form.get('gender')
        weight = float(request.form.get('weight', 0.0))
        height = float(request.form.get('height', 0.0))
        activity = request.form.get('activity_level')
        goal = request.form.get('goal')
        diet = request.form.get('dietary_pref')

        # Keep existing fitness_goal if not provided in the diet dashboard
        fitness_goal = request.form.get('fitness_goal', user_data.fitness_goal if user_data else 'general wellness')


        bmi = calculate_bmi(weight, height)
        bmr = calculate_bmr(weight, height, age, gender)
        daily_cals = calculate_calories(bmr, activity, goal)

        user_data.age = age
        user_data.gender = gender
        user_data.weight = weight
        user_data.height = height
        user_data.activity_level = activity
        user_data.goal = goal
        user_data.dietary_pref = diet
        user_data.bmi = bmi
        user_data.bmr = bmr
        user_data.daily_calories = daily_cals
        user_data.fitness_goal = fitness_goal # Update fitness_goal if it comes from the form, otherwise preserve

        db.session.commit()
        flash('Your diet profile has been saved.', 'success')

        return redirect(url_for('recommendations'))

    # Pass show_navbar=True for dashboard
    return render_template('dashboard.html', user_data=user_data, show_navbar=True)

@app.route('/recommendations')
@login_required
def recommendations():
    """Displays diet recommendations."""
    user_data = UserData.query.filter_by(user_id=session['user_id']).first()
    if not user_data or not user_data.daily_calories:
        flash('Please complete your diet profile first on the dashboard.', 'warning')
        return redirect(url_for('dashboard'))

    diet = user_data.dietary_pref or 'balanced'
    calories = user_data.daily_calories
    goal = user_data.goal.lower()

    meal_recommendations = generate_recommendations(calories, diet, goal)

    # Pass show_navbar=True for recommendations page
    return render_template('recommendations.html', meals=meal_recommendations['meals'],
                            total_calories=meal_recommendations['total_calories'],
                            total_protein=meal_recommendations['total_protein'],
                            total_carbs=meal_recommendations['total_carbs'],
                            total_fat=meal_recommendations['total_fat'],
                            show_navbar=True)


@app.route('/fitness_dashboard', methods=['GET', 'POST'])
@login_required
def fitness_dashboard():
    """Dashboard for fitness-related profile data."""
    user_data = UserData.query.filter_by(user_id=session['user_id']).first()

    if request.method == 'POST':
        # Create user_data if it doesn't exist, otherwise update
        if user_data is None:
            user_data = UserData(user_id=session['user_id'])
            db.session.add(user_data)

        age = int(request.form.get('age', 0))
        gender = request.form.get('gender')
        weight = float(request.form.get('weight', 0.0))
        height = float(request.form.get('height', 0.0))
        activity = request.form.get('activity_level')
        # Preserve existing diet goal if not explicitly set by the fitness dashboard (unlikely, but for safety)
        goal = request.form.get('goal', user_data.goal if user_data else 'maintain_weight')
        fitness_goal = request.form.get('fitness_goal', 'general wellness')

        # Recalculate BMI/BMR/Calories if relevant inputs are provided, otherwise use existing
        bmi = calculate_bmi(weight, height) if height and weight else (user_data.bmi if user_data else 0.0)
        bmr = calculate_bmr(weight, height, age, gender) if all([weight, height, age, gender]) else (user_data.bmr if user_data else 0.0)
        daily_cals = calculate_calories(bmr, activity, goal) if all([bmr, activity, goal]) else (user_data.daily_calories if user_data else 0.0)

        user_data.age = age
        user_data.gender = gender
        user_data.weight = weight
        user_data.height = height
        user_data.activity_level = activity
        user_data.goal = goal
        user_data.fitness_goal = fitness_goal
        user_data.bmi = bmi
        user_data.bmr = bmr
        user_data.daily_calories = daily_cals
        # dietary_pref is not set here, it should retain its value from the diet dashboard if set previously

        db.session.commit()
        flash('Your fitness profile has been saved.', 'success')
        return redirect(url_for('fitness')) # Redirect to fitness recommendations

    # Pass show_navbar=True for fitness dashboard
    return render_template('fitness_dashboard.html', user_data=user_data, show_navbar=True)

@app.route('/fitness')
@login_required
def fitness():
    """Displays fitness recommendations."""
    user_data = UserData.query.filter_by(user_id=session['user_id']).first()
    if not user_data or not user_data.fitness_goal:
        flash('Please complete your fitness profile first on the fitness dashboard.', 'warning')
        return redirect(url_for('fitness_dashboard'))

    fitness_recommendations = generate_fitness_recommendations(user_data)
    # Pass show_navbar=True for fitness recommendations page
    return render_template('fitness.html', exercises=fitness_recommendations['exercises'],
                            yoga=fitness_recommendations['yoga'],
                            show_navbar=True)

@app.route('/logout')
@login_required
def logout():
    session.pop('user_id', None)
    session.pop('email', None)
    session.pop('initial_redirect_type', None)
    flash('Logged out successfully!', 'info')
    # Pass show_navbar=True for logout (redirects to home, which then sets it to False)
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)