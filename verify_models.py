from model.prediction import predict_fitness
from model.plan_generator import generate_plan

def test_ai_models():
    print("Testing Enhanced AI Prediction Model...")
    # Test case: Member wanting to lose 5kg with 4 workouts/week
    res = predict_fitness(25, 80, 175, 85, 75, 4)
    print(f"Result: {res}")
    assert "Status: Overweight" in res
    assert "Predicted weight loss" in res
    assert "weeks" in res

    print("\nTesting Dynamic Plan Generator...")
    # Test case 1: High BMI (Obese) -> Fat Loss
    plan_obese = generate_plan(30, 110, 175)
    print(f"BMI 35.9 Goal: {plan_obese['goal']}")
    assert plan_obese['goal'] == "Fat Loss & HIIT"

    # Test case 2: Low BMI (Underweight) -> Bulking
    plan_under = generate_plan(25, 50, 180)
    print(f"BMI 15.4 Goal: {plan_under['goal']}")
    assert plan_under['goal'] == "Bulking & Strength"

if __name__ == "__main__":
    test_ai_models()
