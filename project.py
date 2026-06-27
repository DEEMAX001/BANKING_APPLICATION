import re 
import sqlite3
from getpass import getpass
from random import randint
from string import digits
from string import ascii_lowercase
from string import ascii_uppercase
from string import punctuation
from time import sleep
import utils
from datetime import datetime
conn = sqlite3.connect('bankk.db')
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS BANKING (id INTEGER PRIMARY KEY AUTOINCREMENT,
            FullName TEXT NOT NULL,
            UserName TEXT NOT NULL,
            Password TEXT NOT NULL,
            Initial_Deposit  FLOAT NOT NULL,
            Account_Number INTEGER NOT NULL,
            Pin TEXT,
            Amount TEXT)
""")
conn.commit()
cursor.execute("""
CREATE TABLE IF NOT EXISTS TRANSACTIONS(
               Id INTEGER PRIMARY KEY AUTOINCREMENT,
               date TEXT NOT NULL,
               Type TEXT NOT NULL,
               Account INTEGER NOT NULL,
               Amount TEXT,
               Balance_after INTEGER NOT NULL
               );
""")
conn.commit()
nickname = digits + ascii_lowercase + ascii_uppercase + '_'
def user_registration():

    print("********** REGISTRATION FORM **********")

    while True:

        FullName = input("Enter your full name : ").strip().lower()
        UserName = input("Enter your username (must contain digits): ").strip()
        Password = getpass("Enter your password : ").strip()
        Initial_Deposit = input("Enter your initial deposit minimun of N2,000 : ").strip()
        pin = getpass("Create your 4-digit pin : ").strip()

        if (
            utils.is_valid_fullname(FullName)

            and utils.is_valid_username(UserName)

            and utils.is_valid_password(Password)
 
            and utils.is_pin(pin)
        ):

            Initial_Deposit = float(Initial_Deposit.replace(",", ""))
            Account_Number = randint(10000000, 99999999)

            cursor.execute("""
            INSERT INTO BANKING (
                FullName,
                UserName,
                Password,
                Initial_Deposit,
                Account_Number,
                Pin
            )
            VALUES (?,?,?,?,?,?)
            """, (
                FullName,
                UserName,
                Password,
                Initial_Deposit,
                Account_Number,
                pin
            ))

            conn.commit()

            print(f"{FullName}, registration successful!")
            print(f"Your account number is {Account_Number}")

            break

        else:
           print("Incorrect details.Try Again!")

def login() :
   username = input("Enter your username : ").strip()
   password = getpass("Enter your passsword : ").strip()
   cursor.execute("SELECT * FROM  BANKING WHERE UserName = ? AND Password = ?",(username ,password))
   user = cursor.fetchone()

   if user:
      print("Login Successful!!")
      return True
   else :
      print("Invalid login details.Try again!")
      
      return False

def deposit() :
   account_number = input("Enter your account number :")
   amount = input("Enter the amount to deposit : ")
   if amount.replace(".","").isdigit() and amount[0] !="-":
      amount = float(amount)
      if amount >= 2000 :
        cursor.execute("SELECT Initial_Deposit FROM BANKING WHERE Account_Number = ?" , (account_number,))
        result = cursor.fetchone()

        if result is None:
            print("Account not found")
            deposit()

         
        balance = result[0]
        new_balance = balance + amount
        cursor.execute("UPDATE BANKING SET Initial_Deposit = ? WHERE Account_Number =?" ,(new_balance ,account_number))
        conn.commit() 
        print("Deposit successful!")
        deposit_history = f"You have successfully deposited {amount} to your balance"
        cursor.execute("""
                        INSERT INTO TRANSACTIONS
                        (date, Type, Account, Amount, Balance_after)
                        VALUES (?, ?, ?, ?, ?)
                        """, (
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "Deposit",
                            account_number,
                            amount,
                            new_balance
                        ))
        conn.commit()
        
      else :
         print('Minimum deposit is 2000')
   else :
      print("Invalid Amount!")

def withdrawal() :
   account_number = input("Enter your account number : ")
   withdrawal_amount = float(input("Enter the amount to withdraw : "))
   original_balance = cursor.execute("SELECT Initial_Deposit  FROM BANKING WHERE Account_Number =? " ,(account_number,))
   original_balance =cursor.fetchone()[0]
   if withdrawal_amount <= original_balance :
      user = input("Enter your four digit pin : ").strip()
      cursor.execute("SELECT Pin FROM BANKING WHERE Account_Number =?" ,(account_number,))
      user_pin = cursor.fetchone()[0]
      if user == user_pin:
       new_balance = original_balance - withdrawal_amount
       withdrawal_history = f"You have successfully withdrawn {withdrawal_amount}"
       cursor.execute("UPDATE BANKING SET Initial_Deposit =? WHERE Account_Number =?", (new_balance , account_number ))
       cursor.execute("""
                        INSERT INTO TRANSACTIONS
                        (date, Type, Account, Amount, Balance_after)
                        VALUES (?, ?, ?, ?, ?)
                        """, (
                            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "Withdrawal",
                            account_number,
                            withdrawal_amount,
                            new_balance
                        ))
       conn.commit() 
       print(f"Withdrawal successful.Your balance is {new_balance}")
      else :
         print("Invalid pin")
   else :
      print("Insuccificient balance.Please Topup!")


def check_balance() :
   account_number = int(input("Enter your account number :"))
   cursor.execute("SELECT Account_Number FROM BANKING WHERE Account_Number =?" ,(account_number ,))
   number = cursor.fetchone()[0]
   if account_number == number :
      user_pin = input("Enter your pin : ").strip()
      cursor.execute("SELECT Pin FROM BANKING WHERE Account_Number = ?" ,(account_number,))
      actual_pin = cursor.fetchone()[0]
      if user_pin == actual_pin :
         cursor.execute("SELECT Initial_Deposit FROM BANKING WHERE Account_Number =?",(account_number,))
         balance = cursor.fetchone()[0]
         print(f"Your balance is :{balance}")
      else :  
         print("Invalid Pin!")
   else :
      print("Account not found!")
      
def transfer() :
   recipient =int(input("Enter recipient's account number : "))
   cursor.execute("SELECT Account_Number FROM BANKING WHERE Account_Number=?" ,(recipient,))
   result = cursor.fetchone()
   if result :
      recipient = result[0]
      amount = float(input("Enter the amount you would love to transfer to this account : "))
      senders = int(input("Enter your account number : "))
      cursor.execute("SELECT Account_Number FROM BANKING WHERE Account_Number =?" ,(senders ,))
      senders = cursor.fetchone()
      if senders:
         senders_account = senders[0]
         cursor.execute("SELECT Initial_Deposit FROM BANKING WHERE Account_Number =?",(senders_account,))
         senders_balance = cursor.fetchone()[0]
         if amount <= senders_balance :
            senders_pin = input("Enter your pin : ").strip()
            cursor.execute("SELECT Pin FROM BANKING WHERE Account_Number =?" , (senders_account,))
            senders_real_pin = cursor.fetchone()[0]
            if senders_real_pin == senders_pin :
                cursor.execute("SELECT Initial_Deposit FROM BANKING WHERE Account_Number =?",(recipient,))
                recipient_bal = cursor.fetchone()[0]
                new_balance = senders_balance - amount  
                recipient_bal +=  amount
                Trasnfer_history =f"You have successfully transferred {new_balance} to the recipient."
                cursor.execute("UPDATE BANKING SET Initial_Deposit = ? WHERE Account_Number = ?" ,(new_balance,senders_account))
                cursor.execute("UPDATE BANKING SET Initial_Deposit = ? WHERE Account_Number =?",(recipient_bal ,recipient))
                cursor.execute("""
                               INSERT INTO TRANSACTIONS
                              (date, Type, Account, Amount, Balance_after)
                               VALUES (?, ?, ?, ?, ?)
                               """, (
                                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                    "Transfer",
                                    senders_account,
                                    amount,
                                    new_balance
                                ))
                conn.commit()
                print("Transfer successful!!")
            else :
               print("Incorrect pin!")
         else :
            print("Insufficient balance. Please Topup!")
      elif senders[0] == recipient :
         print("Cant transfer to self")
      else :
         print("Account not found!")
   else :
      print("Invalid account")
 
def user_loggedin() :
    if logged_in:
            
            while True:

                print("1.Deposit \n2.Withdraw \n3.Check Balance \n4.Transfer \n5.Transaction History \n6.Exit ")
                      
                user_response = int(input("Ans : "))

                if user_response == 1:
                    deposit()
                    sleep(1)

                elif user_response == 2:
                    withdrawal()
                    sleep(1)

                elif user_response == 3:
                    check_balance()
                    sleep(1)

                elif user_response == 4:
                    transfer()
                    sleep(1)

                elif user_response == 5:
                    transaction_history()
                    sleep(1)

                elif user_response == 6 :
                   exit()
                   sleep(1)
                else:
                    print("Invalid Option")
                    sleep(1)
    else:  
            print("Invalid login details. Please Retry!")

def transaction_history():
   account_number = input("Enter your account number : ")
   cursor.execute("SELECT date , Type , Amount , Balance_after FROM TRANSACTIONS WHERE Account =?",(account_number ,))
   result = cursor.fetchall()
   if result :
      print("Here is your transaction history : ")
      for record in result:
         print(f"{record}")
   else :
      print("No record found.")
      sleep(3)

while True:
    print("******************* WELCOME TO OUR BANKING SYSTEM *******************")
    sleep(1)
    print("1. Create an Account")
    sleep(1)
    print("2. Login")
    sleep(1)
    print("3. Access Services")
    sleep(1)
    print("4. Exit")
    sleep(1)
    user_answer = int(input("Choose an option : "))
    if user_answer == 1:

        user_registration()

    elif user_answer == 2:

        logged_in = login()

        user_loggedin()

    elif user_answer == 3:

        print("To access our services, please login")

        logged_in = login()

        user_loggedin()

    elif user_answer == 4:

        print("Thank you for banking with us!")
        break

    else:
        print("Invalid option")
