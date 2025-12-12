name = input("What is your name? ")

print("Hello, {}! Let's calculate your BMI.".format(name))

try:
    weight_kg = float(input("Enter your weight in kilograms (kg): "))
    height_m = float(input("Enter your height in meters (m): "))

    # Calculate BMI
    if height_m > 0:
        bmi = weight_kg / (height_m ** 2)
        print(f"\n{name}, your BMI is: {bmi:.2f}")
    else:
        print("Height must be greater than zero.")

except ValueError:
    print("Invalid input. Please enter numbers for weight and height.")
