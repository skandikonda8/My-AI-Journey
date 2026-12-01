
from app.core.security import (
    hash_password,
    verify_password,
)


def main():
    password = "LearningFastAPI123!"

    hashed = hash_password(password)

    print("Hash created:", hashed.startswith("$argon2"))

    correct = verify_password(
        "LearningFastAPI123!",
        hashed
    )

    incorrect = verify_password(
        "WrongPassword123!",
        hashed
    )

    print("Correct password:", correct)
    print("Wrong password:", incorrect)


if __name__ == "__main__":
    main()
