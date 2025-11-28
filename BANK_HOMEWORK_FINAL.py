from datetime import datetime


class Customer:
    last_id = 0

    def __init__(self, firstname, lastname):
        self.firstname = firstname
        self.lastname = lastname
        Customer.last_id += 1
        self.id = Customer.last_id

    def __repr__(self):
        return f'Customer[{self.id}, {self.firstname}, {self.lastname}]'


class AccountTransaction:
    """
    Represents a single transaction performed on an Account.
    Stores type (DEPOSIT/CHARGE/TRANSFER/INTEREST), amount, details, timestamp.
    """
    def __init__(self, type_, amount, details=""):
        self.type = type_
        self.amount = amount
        self.details = details
        self.timestamp = datetime.now()

    def __repr__(self):
        return f"{self.timestamp} | {self.type} | {self.amount} | {self.details}"


class Account:
    last_id = 1000

    yearly_interest_rate = 0.02

    def __init__(self, customer):
        self.customer = customer
        Account.last_id += 1
        self.id = Account.last_id
        self._balance = 0.0

        self.transactions = []

    def _log_transaction(self, type_, amount, details=""):
        """Internal helper used by all operations to store their history."""
        self.transactions.append(AccountTransaction(type_, amount, details))

    def deposit(self, amount):
        """
        Deposit money into the account.

        Validation:
        - amount must be > 0
        """
        if amount <= 0:
            raise InvalidAmountException('Cannot deposit less or equal to 0')

        self._balance += amount
        self._log_transaction("DEPOSIT", amount, "Deposit to account")

    def charge(self, amount):
        """
        Charge / withdraw money from the account.

        Validation:
        - amount must be > 0
        - must not allow the balance to go below 0
        """
        if amount <= 0:
            raise InvalidAmountException('Cannot charge less or equal to 0')

        if self._balance < amount:
            raise InsufficientFundsException(
                f'Insufficient funds: tried to charge {amount}, balance is {self._balance}'
            )

        self._balance -= amount
        # storing a negative amount in the transaction history
        self._log_transaction("CHARGE", -amount, "Charge from account")

    def __repr__(self):
        return f'Account[{self.id}, {self.customer.lastname}, {self._balance}]'


class Bank:
    def __init__(self, name):
        self.name = name
        self.customer_list = []
        self.account_list = []

    def create_customer(self, firstname, lastname):
        c = Customer(firstname, lastname)
        self.customer_list.append(c)
        return c

    def create_account(self, customer):
        a = Account(customer)
        self.account_list.append(a)
        return a

    def _find_account(self, account_id):
        """Helper: find account object by its id or raise an exception."""
        for acc in self.account_list:
            if acc.id == account_id:
                return acc
        raise BankException(f"Account with id {account_id} not found")

    def transfer_money(self, from_account_id, to_account_id, amount):
        """
        Transfer money between two accounts.

        Validations:
        - amount must be > 0
        - both accounts must exist
        - cannot transfer to the same account
        - insufficient funds handled by Account.charge
        """
        if amount <= 0:
            raise InvalidAmountException("Transfer amount must be > 0")

        from_acc = self._find_account(from_account_id)
        to_acc = self._find_account(to_account_id)

        if from_acc.id == to_acc.id:
            raise BankException("Cannot transfer to the same account")

        # First charge the sender
        from_acc.charge(amount)
        from_acc._log_transaction(
            "TRANSFER_OUT", -amount, f"Transfer to account {to_account_id}"
        )

        # Then deposit to the receiver
        to_acc.deposit(amount)
        to_acc._log_transaction(
            "TRANSFER_IN", amount, f"Transfer from account {from_account_id}"
        )

    def run_daily_interest_updater(self):
        """
        Simulate daily interest update for all accounts, based on yearly_interest_rate.

        For each account:
        - compute daily_rate = yearly_interest_rate / 365
        - interest = balance * daily_rate
        - add interest to balance
        - log an INTEREST transaction
        """
        daily_rate = Account.yearly_interest_rate / 365.0
        for acc in self.account_list:
            if acc._balance <= 0:
                # no interest for not positive balances
                continue
            interest = acc._balance * daily_rate
            acc._balance += interest
            acc._log_transaction(
                "INTEREST", interest, "Daily interest applied"
            )

    def __repr__(self):
        return f'Bank[{self.customer_list}, {self.account_list}]'


class BankException(Exception):
    pass


class InsufficientFundsException(BankException):
    pass


class InvalidAmountException(BankException):
    pass



# FEATURES DEMO


bank = Bank('SGH Bank')

#  customers and accounts
c1 = bank.create_customer('John', 'Smith')
a1 = bank.create_account(c1)

c2 = bank.create_customer('Alice', 'Johnson')
a2 = bank.create_account(c2)

print("\nTesting invalid deposit")
try:
    a1.deposit(-500)
except InvalidAmountException as be:
    print("InvalidAmountException caught:", be)

print("\nPerforming valid operations")
a1.deposit(1000)
print("After depositing 1000 to a1:", a1)

try:
    a1.charge(200)
    print("After charging 200 from a1:", a1)
except BankException as be:
    print("BankException during charge:", be)

print("\nTesting transfer")
try:
    bank.transfer_money(a1.id, a2.id, 300)
    print("After transferring 300 from a1 to a2:")
    print("a1:", a1)
    print("a2:", a2)
except BankException as be:
    print("BankException during transfer:", be)

print("\nRunning daily interest updater")
bank.run_daily_interest_updater()
print("a1 after interest:", a1)
print("a2 after interest:", a2)

print("\nTransaction history for a1")
for t in a1.transactions:
    print(t)

print("\n Transaction history for a2")
for t in a2.transactions:
    print(t)

print("\nContinuing execution.")
