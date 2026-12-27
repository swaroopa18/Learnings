def count():
    print("start")
    yield 1
    print("middle")
    yield 2
    print("end")

g = count()
print("created")
print(next(g))
print(list(g))
print(list(g))

#------------------

# You have a 10 GB log file and need the first 5 lines containing "ERROR", on a machine with 2 GB of RAM.

# Write it using a generator. Then tell me:

# Why is this better than f.readlines()?
# How do you stop after 5 matches without reading the rest of the file?

def read(file_path):
        with open(file_path) as file:
                error_lines = (line for line in file if "ERROR" in line)
                for count, line in enumerate(error_lines, start=1):
                        print(line, end="")
                        if count==5:
                                break

