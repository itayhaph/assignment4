from persistence import *

import sys

def main(args : list[str]):
    inputfilename : str = args[1]
    with open(inputfilename) as inputfile:
        for line in inputfile:
            splittedline : list[str] = line.strip().split(", ")
            # processing the activity with values from the input file
            repo.product.process_activity(int(splittedline[0]), int(splittedline[1]), int(splittedline[2]), splittedline[3])

if __name__ == '__main__':
    main(sys.argv)