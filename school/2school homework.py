# name : marco (tang siu kit)
#class : 2c
#number : 25

print("Hello World!")

name = input('What is your name? ')
print('Hi', name)

def get_number(prompt):
	"""Prompt until the user enters a valid number and return it as float."""
	while True:
		s = input(prompt)
		try:
			# Accept integers or decimals
			return float(s)
		except ValueError:
			print("Please enter a valid number (e.g. 3, 4.5).")

num1 = get_number('Enter the first number: ')
num2 = get_number('Enter the second number: ')

# Compute results
sum_result = num1 + num2
difference = num1 - num2
product = num1 * num2
quotient = None
if num2 != 0:
	quotient = num1 / num2

# Print results clearly
print(f"\nResults for {name}:")
print(f"{num1} + {num2} = {sum_result}")
print(f"{num1} - {num2} = {difference}")
print(f"{num1} * {num2} = {product}")
if quotient is None:
	print(f"{num1} / {num2} = undefined (division by zero)")
else:
	print(f"{num1} / {num2} = {quotient}")
