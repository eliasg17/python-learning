# comment
name = input("What's your name? ")

name = name.strip() #removes whitespaces

#name = name.capitalize()
name = name.title()

#first = name.split()[0] #returns only the first word of the string

#print("Hello, " + name + "!")
#print("Hello,", name, name)
#print("Hello", name, sep = " ", end = "!\n")
#print(f"Hello, {first}!")

#print('Hello "Friend"')
#or
#print("Hello \"Friend\"")

#Functions

def hello(to="world"):
    print("Hello, " + to + "!")

hello(name)