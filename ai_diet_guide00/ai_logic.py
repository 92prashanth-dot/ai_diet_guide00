def calculate_bmi(weight, height):
    """Calculate Body Mass Index (BMI)"""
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
        'lose': 0.85,
        'maintain': 1.0,
        'gain': 1.15
    }

    calories = bmr * activity_factors.get(activity_level, 1.2)
    return round(calories * goal_factors.get(goal, 1.0))

def generate_recommendations(calories, dietary_pref, goal):
    """Generate personalized meal recommendations with Indian meals"""
    # Sample Indian meal database
    # Calorie/macro values are rough estimates and should be refined for a real app
    indian_meals_db = {
        'vegetarian': {
            'breakfast': [
                {'name': 'Idli with Sambar & Chutney', 'calories': 300, 'protein': 8, 'carbs': 60, 'fat': 4},
                {'name': 'Poha (flattened rice)', 'calories': 250, 'protein': 5, 'carbs': 45, 'fat': 6},
                {'name': 'Upma (semolina)', 'calories': 280, 'protein': 6, 'carbs': 50, 'fat': 7},
                {'name': 'Besan Cheela (gram flour pancake)', 'calories': 320, 'protein': 12, 'carbs': 40, 'fat': 10}
            ],
            'lunch': [
                {'name': 'Dal, Rice, and Sabzi (mixed vegetables)', 'calories': 550, 'protein': 18, 'carbs': 80, 'fat': 15},
                {'name': 'Paneer Butter Masala with Roti', 'calories': 600, 'protein': 25, 'carbs': 70, 'fat': 25},
                {'name': 'Vegetable Biryani with Raita', 'calories': 500, 'protein': 15, 'carbs': 75, 'fat': 18},
                {'name': 'Chole Bhature (chickpea curry with fried bread)', 'calories': 700, 'protein': 20, 'carbs': 90, 'fat': 30} # Higher calorie option
            ],
            'dinner': [
                {'name': 'Lauki (bottle gourd) Sabzi with 2 Rotis', 'calories': 400, 'protein': 10, 'carbs': 60, 'fat': 10},
                {'name': 'Palak Paneer with Whole Wheat Roti', 'calories': 480, 'protein': 20, 'carbs': 55, 'fat': 20},
                {'name': 'Mixed Vegetable Curry with Brown Rice', 'calories': 450, 'protein': 12, 'carbs': 65, 'fat': 15},
                {'name': 'Khichdi (lentil and rice porridge)', 'calories': 380, 'protein': 15, 'carbs': 50, 'fat': 12}
            ]
        },
        'keto': { # Keto adaptation for Indian cuisine is challenging, these are approximations
            'breakfast': [
                {'name': 'Anda Bhurji (Scrambled Eggs) with Avocado', 'calories': 450, 'protein': 20, 'carbs': 8, 'fat': 35},
                {'name': 'Paneer Scramble with Spinach', 'calories': 400, 'protein': 22, 'carbs': 10, 'fat': 30},
                {'name': 'Keto Coffee with Ghee', 'calories': 300, 'protein': 2, 'carbs': 1, 'fat': 32}
            ],
            'lunch': [
                {'name': 'Chicken Tikka Salad (no croutons)', 'calories': 500, 'protein': 35, 'carbs': 10, 'fat': 35},
                {'name': 'Fish Curry (coconut milk based) with Cauliflower Rice', 'calories': 480, 'protein': 30, 'carbs': 12, 'fat': 30},
                {'name': 'Mutton Rogan Josh (gravy only) with Keto Roti (almond flour)', 'calories': 600, 'protein': 40, 'carbs': 15, 'fat': 40}
            ],
            'dinner': [
                {'name': 'Butter Chicken (gravy only) with Sauteed Broccoli', 'calories': 550, 'protein': 40, 'carbs': 10, 'fat': 38},
                {'name': 'Palak Paneer (no roti) with Cucumber Salad', 'calories': 450, 'protein': 25, 'carbs': 15, 'fat': 30},
                {'name': 'Keema Curry with Green Beans', 'calories': 500, 'protein': 35, 'carbs': 12, 'fat': 32}
            ]
        },
        'balanced': { # Includes both vegetarian and non-vegetarian options
            'breakfast': [
                {'name': 'Dosa with Sambar & Chutney', 'calories': 350, 'protein': 10, 'carbs': 65, 'fat': 5},
                {'name': 'Aloo Paratha with Curd', 'calories': 400, 'protein': 10, 'carbs': 60, 'fat': 15},
                {'name': 'Boiled Eggs (2) with Whole Wheat Toast', 'calories': 280, 'protein': 15, 'carbs': 30, 'fat': 12},
                {'name': 'Fruit Smoothie with Protein Powder', 'calories': 300, 'protein': 20, 'carbs': 40, 'fat': 5}
            ],
            'lunch': [
                {'name': 'Chicken Curry with Rice & Salad', 'calories': 600, 'protein': 35, 'carbs': 70, 'fat': 20},
                {'name': 'Rajma Chawal (kidney beans with rice)', 'calories': 550, 'protein': 20, 'carbs': 80, 'fat': 15},
                {'name': 'Fish Fry with Dal and Chapati', 'calories': 580, 'protein': 30, 'carbs': 65, 'fat': 22},
                {'name': 'Thali (small portions of dal, sabzi, roti, rice)', 'calories': 650, 'protein': 25, 'carbs': 90, 'fat': 20}
            ],
            'dinner': [
                {'name': 'Mixed Dal with 2 Rotis', 'calories': 400, 'protein': 18, 'carbs': 55, 'fat': 10},
                {'name': 'Grilled Chicken and Vegetable Skewers', 'calories': 480, 'protein': 30, 'carbs': 20, 'fat': 28},
                {'name': 'Egg Curry with Brown Rice', 'calories': 450, 'protein': 20, 'carbs': 50, 'fat': 20},
                {'name': 'Paneer Bhurji with Salad', 'calories': 400, 'protein': 22, 'carbs': 15, 'fat': 25}
            ]
        }
    }

    calorie_factor = calories / 2000  # 2000 is still a baseline for scaling

    recommendations = []
    # Use the specific Indian meal database
    meal_plan = indian_meals_db.get(dietary_pref.lower(), indian_meals_db['balanced'])

    for meal_type in ['breakfast', 'lunch', 'dinner']:
        # Simple selection - picks the first meal for now.
        # You might want to add logic to pick randomly or based on specific criteria.
        meal = meal_plan[meal_type][0].copy()
        meal['calories'] = round(meal['calories'] * calorie_factor)
        meal['protein'] = round(meal['protein'] * calorie_factor, 1)
        meal['carbs'] = round(meal['carbs'] * calorie_factor, 1)
        meal['fat'] = round(meal['fat'] * calorie_factor, 1)
        recommendations.append(meal)

    return {
        'meals': recommendations,
        'total_calories': sum(meal['calories'] for meal in recommendations),
        'total_protein': round(sum(meal['protein'] for meal in recommendations), 1),
        'total_carbs': round(sum(meal['carbs'] for meal in recommendations), 1),
        'total_fat': round(sum(meal['fat'] for meal in recommendations), 1)
    }