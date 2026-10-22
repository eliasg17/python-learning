#x = float(input("What's x? "))
#y = int(input("What's y? "))

#z = round(x + y)

#print(f"{z:,}") #use a , as thousands separator
#print(f"{z:.2f}") #round to 2 decimals

def main():
    x = int(input("What's x? "))
    print("x squared is", square(x))

def square(n):
    return n * n

main()