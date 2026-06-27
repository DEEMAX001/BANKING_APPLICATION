from string import digits, ascii_lowercase, ascii_uppercase
from string import punctuation

nickname = digits + ascii_lowercase + ascii_uppercase + '_'
passwordChecker = ascii_uppercase + ascii_lowercase + digits + punctuation
def is_valid_fullname(fullname):
    return all(letter not in digits for letter in fullname) and 4 <= len(fullname) <= 255


def is_valid_username(username):
    return  (0 <= len(username) <= 20) and all(each_word in nickname for each_word in username) and any(char in digits for char in username)

def is_valid_password(password):
    return 8 <= len(password) <= 30 and all(eachpass in passwordChecker for eachpass in password)

def is_initial_deposit(initial_deposit):
    return  initial_deposit.replace(".", "").replace("," , "").isdigit() and float(initial_deposit.replace(",", "")) >= 2000

def is_pin(pin) :
    return  pin.isdigit() and len(pin) == 4


