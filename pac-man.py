# TODO Upload project without tools folder. Rule commented at .gitignore
import sys

from pacman import main

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(
            "Required only one argument: Filepath of the configuration file."
        )

    main(sys.argv[1])
