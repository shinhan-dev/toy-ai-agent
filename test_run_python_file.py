from functions.run_python_file import run_python_file

test_args = [
("calculator", "main.py"),
("calculator", "main.py", ["3 + 5"]) ,
("calculator", "tests.py") ,
("calculator", "../main.py"),
("calculator", "nonexistent.py"),
("calculator", "lorem.txt") ,
]


for index, item in enumerate(test_args):
#    print(f"\n*Test{index+1}  arguments: {item}")
    print(run_python_file(*item))
#    print("============\n")

