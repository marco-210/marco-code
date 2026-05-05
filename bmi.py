def calculate_bmi(weight_kg, height_m):
    """Calculates the Body Mass Index (BMI) using the formula: weight / (height * height)."""
    if height_m <= 0 or weight_kg <= 0:
        return None # Return None if inputs are zero or negative

    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2) # Round the result to two decimal places

def interpret_bmi(bmi):
    """Interprets the calculated BMI score based on standard medical guidelines."""
    if bmi is None:
        return "Invalid input provided."
    elif bmi < 18.5:
        return "Underweight (Needs weight gain)"
    elif 18.5 <= bmi < 24.9:
        return "Normal Weight (Healthy range)"
    elif 25.0 <= bmi < 29.9:
        return "Overweight (Caution recommended)"
    else: # BMI >= 30.0
        return "Obesity (Consult a healthcare professional)"

def main_bmi_calculator():
    """Main function to run the BMI calculator interface."""
    print("===============================")
    print("✨ BMI CALCULATOR (Metric Units) ✨")
    print("===============================")
    print("Please enter your weight in kilograms (kg) and height in meters (m).")

    try:
        # Get inputs from user
        weight = float(input("Enter your weight (in kg): "))
        height = float(input("Enter your height (in m): "))

        # 1. Calculate the BMI
        bmi_score = calculate_bmi(weight, height)

        if bmi_score is not None:
            # 2. Interpret the result
            interpretation = interpret_bmi(bmi_score)

            print("\n" + "="*30)
            print(f"✅ Your BMI Score is: {bmi_score}")
            print(f"🎯 Interpretation: {interpretation}")
            print("="*30)
        else:
            print("\n[ERROR] Please enter positive values for both weight and height.")

    except ValueError:
        # Handles cases where the user inputs text instead of numbers
        print("\n[ERROR] Invalid input. Please ensure you enter numerical values only.")


# Run the program
if __name__ == "__main__":
    main_bmi_calculator()
