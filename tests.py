
from functions.write_file import write_file
def main():
    working_dir = "calculator"

    # print(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))
    # write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet")
    print(write_file("calculator", "/tmp/temp.txt", "this should not be allowed"))
    print(write_file( working_dir, "/pkg2/temp.txt", "this should not be allowed"))




main()