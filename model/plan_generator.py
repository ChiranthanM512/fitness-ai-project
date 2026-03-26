def generate_plan(age, weight, height, weeks=0):
    """
    Generates a personalized workout plan based on BMI, age, and training duration (weeks).
    Implementing Progressive Overload and Beginner-Friendliness.
    """
    height_m = height / 100
    bmi = weight / (height_m ** 2) if height_m > 0 else 0
    
    # Determine Intensity Level based on Weeks
    if weeks <= 2:
        intensity = "Beginner (Phase 1: Foundation)"
        modifier = "Light "
        volume = "2 sets x 12 reps"
    elif weeks <= 8:
        intensity = "Intermediate (Phase 2: Hypertrophy)"
        modifier = "Moderate "
        volume = "3 sets x 10 reps"
    else:
        intensity = "Advanced (Phase 3: Elite/Power)"
        modifier = "High Intensity "
        volume = "4 sets x 6-8 reps"

    # Base Routines modified by intensity
    if bmi < 18.5:
        goal = "Bulking & Strength"
        routine = {
            "Monday": f"{modifier}Bulgarian Split Squats ({volume})",
            "Tuesday": f"{modifier}Push Ups / Bench Press ({volume})",
            "Wednesday": "Active Recovery: Yoga & Mobility",
            "Thursday": f"{modifier}Pull Ups / Lat Pulldowns ({volume})",
            "Friday": f"{modifier}Deadlift Technique / Heavy Pull ({volume})",
            "Saturday": "Skill Work: Boxing or Swimming",
            "Sunday": "Rest & Nutritional Reset"
        }
    elif bmi >= 30:
        goal = "Fat Loss & HIIT"
        routine = {
            "Monday": f"{modifier}Low Impact Cardio / 20min HIIT",
            "Tuesday": f"{modifier}Bodyweight Squats & Core ({volume})",
            "Wednesday": f"{modifier}Walking Lunges & Planks ({volume})",
            "Thursday": "Steady State Cardio (Swimming/Cycling)",
            "Friday": f"{modifier}Full Body Circuit ({volume})",
            "Saturday": "Long Duration Outdoor Walk",
            "Sunday": "Mobility & Foam Rolling"
        }
    else:
        goal = "Performance & Maintenance"
        routine = {
            "Monday": f"{modifier}Full Body Power ({volume})",
            "Tuesday": f"{modifier}Upper Body Push ({volume})",
            "Wednesday": "Dynamic Athlethics / Sprint Drills",
            "Thursday": f"{modifier}Upper Body Pull ({volume})",
            "Friday": f"{modifier}Compound Leg Day ({volume})",
            "Saturday": "Recreational Sport / Long Run",
            "Sunday": "Total Rest / Mindfulness"
        }
        
    return {
        "goal": goal, 
        "routine": routine, 
        "intensity": intensity,
        "weeks": weeks
    }
