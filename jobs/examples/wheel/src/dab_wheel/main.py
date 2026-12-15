import sys


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "world"
    print(f"hello {name} from dab_wheel 0.1.0")
