from jev import classify_feedback

feedback = input("Enter some feedback: ")

try:
    result = classify_feedback(feedback)
    print(f"Classification: {result}")
except Exception as error:
    print(f"Something went wrong: {error}")