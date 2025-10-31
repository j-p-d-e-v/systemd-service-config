from time import sleep

def print_hello():
    for i in range(0,200):
        print("Hello {}".format(i))
        sleep(1)
    print("Completed")
print_hello()
