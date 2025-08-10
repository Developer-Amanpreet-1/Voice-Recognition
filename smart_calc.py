import speech_recognition as sr
from tkinter import *
from pygame import mixer
import re # Import regular expression module

mixer.init()

def click(value):
    ex = entryField.get()
    if value == 'AC':
        entryField.delete(0, END)
    elif value == '+':
        entryField.insert(END, "+")
        return
    elif value == '=':
        try:
            ans = eval(ex)
            entryField.delete(0, END)
            entryField.insert(0, ans)
        except Exception as e:
            entryField.delete(0, END)
            entryField.insert(0, "Error")
    else:
        entryField.insert(END, value)

def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    if b == 0:
        return "Error: Div by 0"
    return a / b

def percentage(a):
    return a / 100

def modulus(a, b):
    return a % b

operations = {
    'ADD': add, 'PLUS': add, 'SUM': add,
    'SUBTRACT': subtract, 'MINUS': subtract,
    'MULTIPLY': multiply, 'TIMES': multiply, 'PRODUCT': multiply,
    'DIVIDE': divide, 'DIVISION': divide, 'DIVIDED BY': divide,
    'MODULUS': modulus, 'MOD': modulus,
    'PERCENTAGE': percentage, 'PERCENT': percentage # Corrected typo for consistency
}

def findNumbers(text_list):
    numbers = []
    # Use regular expression to find numbers, including decimals
    # Also handle common spoken number words if needed, but for simplicity,
    # we'll focus on digit-based numbers in the recognized text for now.
    # If "one two three" is spoken, speech_recognition might return "123" or "one hundred twenty three"
    # Depending on how Google's API returns numbers, you might need more complex parsing.
    # For now, let's assume it returns digits or words that can be converted to float.

    # This regex finds sequences of digits, optionally with a decimal point
    number_pattern = r'\d+\.?\d*'
    
    combined_text = " ".join(text_list) # Join the list back to a string for regex search
    
    found_digits = re.findall(number_pattern, combined_text)
    
    for num_str in found_digits:
        try:
            numbers.append(float(num_str))
        except ValueError:
            pass # Ignore if it's not a valid number string
    
    # Also try to convert words directly if they are numeric
    for word in text_list:
        try:
            # Check if the word itself is a number (e.g., "five" -> 5.0)
            # This is a very basic attempt and might need a more comprehensive word-to-number library
            # For direct digit strings:
            if word.isdigit() or (word.replace('.', '', 1).isdigit() and word.count('.') <= 1):
                 numbers.append(float(word))
            # You could add a dictionary mapping "one" to 1, "two" to 2, etc. here
        except ValueError:
            continue
            
    # Remove duplicates if numbers are found by both methods
    return sorted(list(set(numbers)))


# Function for mic button
def mic_button_action():
    mixer.music.load('tappingmic-90213.mp3') # Make sure this file exists
    mixer.music.play()
    s = sr.Recognizer()
    print("I am listening...")
    entryField.delete(0, END) # Clear previous entry
    entryField.insert(0, "Listening...")

    with sr.Microphone() as m:
        try:
            s.adjust_for_ambient_noise(m, duration=0.5) # Increased duration slightly for better noise adjustment
            audio = s.listen(m, timeout=5) # Add a timeout for listening
            entryField.delete(0, END)
            entryField.insert(0, "Processing...")
            
            text = s.recognize_google(audio, language='en-IN').upper()
            print("You said:", text)
            entryField.delete(0, END)
            entryField.insert(0, text) # Show recognized text in the entry field

            text_list = text.split(' ')
            
            operator_found = None
            for word in text_list:
                if word.upper() in operations:
                    operator_found = operations[word.upper()]
                    break
            
            if operator_found:
                numbers = findNumbers(text_list)
                print("Detected Numbers:", numbers)

                if operator_found == percentage:
                    if len(numbers) >= 1:
                        result = operator_found(numbers[0])
                        entryField.delete(0, END)
                        entryField.insert(0, result)
                    else:
                        entryField.delete(0, END)
                        entryField.insert(0, "Error: Need a number for percentage")
                elif len(numbers) >= 2:
                    result = operator_found(numbers[0], numbers[1])
                    entryField.delete(0, END)
                    entryField.insert(0, result)
                else:
                    entryField.delete(0, END)
                    entryField.insert(0, "Error: Not enough numbers")
            else:
                entryField.delete(0, END)
                entryField.insert(0, "Error: No operator found")

        except sr.WaitTimeoutError:
            entryField.delete(0, END)
            entryField.insert(0, "Timeout: No speech detected")
            print("Timeout: No speech detected.")
        except sr.UnknownValueError:
            entryField.delete(0, END)
            entryField.insert(0, "Could not understand audio")
            print("Sorry, I did not understand that.")
        except sr.RequestError as e:
            entryField.delete(0, END)
            entryField.insert(0, f"Speech service error: {e}")
            print(f"Could not request results from Google Speech Recognition service; {e}")
        except Exception as e:
            entryField.delete(0, END)
            entryField.insert(0, f"An error occurred: {e}")
            print(f"An unexpected error occurred: {e}")

# Create the main window
root = Tk()
root.title("Voice Calculator") # Changed title

# calc display
entryField = Entry(root, font=('aiter', 20, 'bold'), bg='lightgray', bd=10, relief=SUNKEN, width=20)
entryField.grid(row=0, column=0, columnspan=5) # Adjusted columnspan to match button grid

button_text_list = ['Mic', 'AC', '*', '%', '/',
                    '1', '2', '3', '+',
                    '4', '5', '6', '-',
                    '7', '8', '9', '.',
                    '0', '='] # Adjusted layout for better button distribution

rowvalue = 1
columnvalue = 0

for i in button_text_list:
    if i == 'Mic':
        button = Button(root, width=5, height=2, bd=2, text=i, bg="orange", fg='black', command=mic_button_action)
    else:
        button = Button(root, width=5, height=2, bd=2, text=i, bg="dodgerblue3", fg='white', command=lambda button=i: click(button))

    button.grid(row=rowvalue, column=columnvalue, padx=2, pady=2) # Added padding for better appearance
    columnvalue += 1
    if columnvalue > 4: # Changed to 4 since we have 5 columns (0-4)
        rowvalue += 1
        columnvalue = 0

# Start the GUI loop
root.mainloop()