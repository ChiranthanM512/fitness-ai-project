from sklearn.tree import DecisionTreeClassifier
import numpy as np

def predict_fitness(age, weight, height, start_weight, target_weight, workouts_per_week):
    """
    Enhanced AI logic to predict fitness status and weight loss trends.
    Uses height, weight, and workout frequency.
    """
    # 1. Calculate BMI
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    
    # 2. Determine Current Status
    if bmi < 18.5: status = "Underweight"
    elif 18.5 <= bmi < 25: status = "Fit"
    elif 25 <= bmi < 30: status = "Overweight"
    else: status = "Obese"
    
    # 3. Predict Weight Loss
    # Simple heuristic: 1 workout/week ~ 0.1kg loss/week, + metabolic factor
    age_factor = (50 - age) / 100 # Younger people lose slightly faster in this demo
    base_loss_per_week = (workouts_per_week * 0.15) + age_factor
    
    if target_weight < weight:
        total_to_lose = weight - target_weight
        weeks_to_goal = total_to_lose / max(0.1, base_loss_per_week)
        prediction_text = (
            f"Status: {status} (BMI: {bmi:.1f}). "
            f"Predicted weight loss: {base_loss_per_week:.2f} kg/week. "
            f"Estimated time to reach your {target_weight}kg goal: {weeks_to_goal:.1f} weeks."
        )
    else:
        prediction_text = (
            f"Status: {status} (BMI: {bmi:.1f}). "
            f"Your current weight is already at or below your target."
        )
        
    return prediction_text
