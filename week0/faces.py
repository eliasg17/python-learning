def main():
    x = str(input("Provide a string input: "))
    print(convert(x))

def convert(text):
    return text.replace(":)", "🙂").replace(":(", "🙁")

main()