# # TODO Delete this file before eval

# import sys

# from pacman.backend.infrastructure.json.json_conf_repository import (
#     JsonConfRepository,
# )

# if len(sys.argv) != 2:
#     sys.exit("Dos args minimo")
# file_path: str = sys.argv[1]


# try:
#     config = JsonConfRepository().get(file_path)
# except Exception as err:  # noqa: BLE001
#     sys.exit(f"[ERROR]: {err}")

# print(config)
