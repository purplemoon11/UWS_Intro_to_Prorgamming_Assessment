import pickle
import time

# Pickle File Name
USER_FIlE = "users.pkl"

def load_users():
    """
    Function Opens Loads and Closes the pickle file

    Returns:
        dist[any, any]: Users list
    """
    try:
        file = open(USER_FIlE, "rb")
        users = pickle.load(file)
        file.close()
        return users
    except:
        return {}


def save_users(users):
    """
    Function saves the user data and dump it to the pickle file

    Parameters:
        Any: user data which contains username, first_name, last_name, dob and password

    Returns:
        None
    """
    try:
        file = open(USER_FIlE, "wb")
        pickle.dump(users, file)
        file.close()
    except:
        print("Error saving users")
        return False


def create_username(first_name, last_name, dob):
    """
    Generates a username using first name, last name and date of birth.

    The username format is:
        first 3 letters of first name +
        first 3 letters of last name +
        first 4 digits of DOB (ddmmyyyy without /)

    Parameters:
        first_name (str): User's first name
        last_name (str): User's last name
        dob (str): Date of birth in format dd/mm/yyyy

    Returns:
        str: Generated username
    """
    return first_name[:3].lower() + last_name[:3].lower() + dob.replace("/", "")[:4]

def check_password(password):
    """
    Validates a password based on security rules.

    Rules:
        - Must be between 6 and 12 characters
        - Must contain at least one uppercase letter
        - Must contain at least one lowercase letter
        - Must contain at least one number

    Parameters:
        password (str): User password input

    Returns:
        bool: True if password is valid, False otherwise
    """
    try:
        if len(password) < 6 or len(password) > 12:
            return False

        upper_case = 0
        lower_case = 0
        number = 0

        for i in password:

            if i.isupper():
                upper_case = 1

            if i.islower():
                lower_case = 1

            if i.isdigit():
                number = 1

        if upper_case == 1 and lower_case == 1 and number == 1:
            return True

        return False
    except:
        return False

def register(users):
    """
    Registers a new user into the system.

    Steps:
        - Takes user input (first name, last name, DOB, password)
        - Generates username
        - Checks if username already exists
        - Validates password rules
        - Stores user with login tracking fields (attempts, lock status)

    Parameters:
        users (dict): Existing users database

    Returns:
        dict: Status of registration (success or error message)
    """
    try:
        # input for user data
        first_name = input("Enter first name: ")
        last_name = input("Enter last name: ")
        dob = input("Enter dob: ")
        password = input("Enter password: ")

        # create a username
        username = create_username(first_name, last_name, dob)

        # checks if username exists
        if username in users:
            print("User already exists")
            return {"status": "error", "message": "Username already exists"}

        # check password for capitalization, numbers and lower case letter
        if not check_password(password):
            return {"status": "error", "message": "Invalid password"}
        users[username] = {
            "first_name": first_name,
            "last_name": last_name,
            "dob": dob,
            "password": password,
            "attempts": 0, # Login attempt until 3 times
            "locked_until": 0 # Time till next login (Until 5 minutes for next login)
        }
        save_users(users)
        return {
            "status": "success",
            "message": "Registration successful",
            "username": username
        }
    except:
        print("Error")
        return {"status": "error", "message": "Registration failed"}

def login(users):
    """
        Authenticates a user login attempt.

        Features:
            - Checks if user exists
            - Enforces 3 incorrect attempt limit
            - Locks account for 5 minutes after 3 failed attempts
            - Resets attempts after successful login or lock expiry

        Parameters:
            users (dict): Existing users database

        Returns:
            dict: Login status (success or error message)
        """
    try:
        username = input("Enter username: ")
        password = input("Enter password: ")

        if username not in users:
            print("User does not exist")
            return {"status": "error", "message": "User does not exist"}

        user = users[username]

        if user["locked_until"] > time.time():
            remaining = int(user["locked_until"] - time.time())
            print(f"Account locked. Try again in {remaining} seconds")
            return {"status": "error", "message": "Account locked"}

        if user["locked_until"] != 0 and user["locked_until"] <= time.time():
            user["attempts"] = 0
            user["locked_until"] = 0

        if user["password"] == password:
            print("Login successful")
            user["attempts"] = 0
            save_users(users)
            return {"status": "success", "message": "Login successful"}

        user["attempts"] += 1
        print(f"Wrong password. Attempt {user['attempts']}/3")

        if user["attempts"] >= 3:
            user["locked_until"] = time.time() + 300
            print("Account locked for 5 minutes")

        save_users(users)

        return {"status": "error", "message": "Wrong password"}

    except:
        print("Login failed")
        return {"status": "error", "message": "Login failed"}

def update_user(users, old_username):
    """
        Updates user profile information.

        Features:
            - Allows updating first name, last name, and DOB
            - Keeps existing values if input is blank
            - Regenerates username based on updated data
            - Moves user data if username changes

        Parameters:
            users (dict): Existing users database
            old_username (str): Current username to update

        Returns:
            dict: Updated user data and status message
        """
    try:
        if old_username not in users:
            print("User not found")
            return users

        user = users[old_username]

        first_name = input("Enter new first name: ") or user["first_name"]
        last_name = input("Enter new last name: ") or user["last_name"]
        dob = input("Enter new dob (dd/mm/yyyy): ") or user["dob"]

        # create new username from updated data
        new_username = create_username(first_name, last_name, dob)

        # update data
        user["first_name"] = first_name
        user["last_name"] = last_name
        user["dob"] = dob

        # if username changes, move record
        if new_username != old_username:
            users[new_username] = user
            del users[old_username] # deletes the old user to save new user
            print(f"Username updated: {new_username}")
        else:
            users[old_username] = user
        # save the user data
        save_users(users)
        print("User updated")
        return {"status": "success", "message": "User updated successfully", "data": users}
    except:
        return {"status": "error", "message": "User data could not be updated"}

def admin(users):
    """
    Displays all registered users (admin function).

    Parameters:
        users (dict): Existing users database

    Returns:
        dict: User list with status message
    """
    try:
        print(users)
        return {"status": "success", "message": "Users fetched successfully", "data": users}
    except:
        return {"status": "error", "message": "User does not exist"}

def main():
    """
    Main entry point of the application.

    This function:
        - Loads user data from the pickle file
        - Displays a menu-driven interface
        - Handles user actions (register, login, admin view)
        - Runs continuously until the user chooses to exit

    Flow:
        1. Load existing users
        2. Show menu
        3. Perform selected operation
        4. Repeat until exit

    Returns:
        None
    """
    users = load_users()
    while True:
        print("\n1. Register")
        print("2. Login")
        print("3. View users (admin)")
        print("4. Exit")

        choice = input("Choose option: ")

        if choice == "1":
            register(users)
        elif choice == "2":
            login(users)
        elif choice == "3":
            admin(users)
        elif choice == "4":
            break
        else:
            print("Invalid option")
main()