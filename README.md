# tdd-workshop

A deliberately small banking system used for hands-on **Test-Driven Development (TDD)** training,
focused on **Red → Green → Refactor** and safe architectural evolution.

---

## Project layout

```
banking/
  __init__.py        # public API surface
  exceptions.py      # domain-specific exceptions
  transaction.py     # Transaction value object
  account.py         # Account – core domain model
  bank.py            # Bank – account registry & transfers
tests/
  test_account.py    # Account unit tests
  test_bank.py       # Bank unit tests
pyproject.toml
requirements.txt
```

---

## Quick start

```bash
# 1. Install dependencies (Python ≥ 3.10 required)
pip install -e ".[dev]"

# 2. Run the full test suite
pytest -v

# 3. Run tests with coverage
pytest --cov=banking --cov-report=term-missing
```

---

## Domain overview

| Class | Responsibility |
|---|---|
| `Account` | Holds a balance, records deposits / withdrawals, keeps transaction history |
| `Bank` | Creates accounts, looks them up, orchestrates transfers |
| `Transaction` | Immutable record of a single operation (deposit, withdrawal, transfer) |
| `InsufficientFundsError` | Raised when a debit would exceed the available balance |
| `AccountNotFoundError` | Raised when looking up a non-existent account |
| `InvalidAmountError` | Raised when a zero or negative amount is supplied |

---

## TDD workshop exercises

The exercises below follow the classic **Red → Green → Refactor** cycle.
Work through them in order; each builds on the last.

### Exercise 1 – Overdraft protection (🔴 start here)

> **Goal:** an account may be configured with an overdraft limit so that
> withdrawals can go below zero, down to `-overdraft_limit`.

1. **Red** – Write a failing test in `tests/test_account.py`:
   ```python
   def test_withdrawal_within_overdraft_succeeds():
       account = Account("ACC-X", "Charlie", overdraft_limit=50.0)
       account.deposit(20.0)
       account.withdraw(60.0)        # goes 40 below zero – within limit
       assert account.balance == -40.0
   ```
2. **Green** – Add the `overdraft_limit` parameter to `Account.__init__` and
   update `withdraw` to allow the balance to go down to `-overdraft_limit`.
3. **Refactor** – Remove duplication; ensure the error message is still clear
   when the limit is exceeded.

---

### Exercise 2 – Interest application

> **Goal:** a `Bank` can apply a percentage interest rate to all accounts.

1. **Red** – Write a failing test in `tests/test_bank.py`:
   ```python
   def test_apply_interest_increases_all_balances():
       bank = Bank()
       alice = bank.create_account("Alice")
       alice.deposit(1000.0)
       bank.apply_interest(rate=0.05)   # 5 %
       assert alice.balance == 1050.0
   ```
2. **Green** – Implement `Bank.apply_interest(rate)`.
3. **Refactor** – How would you handle accounts with a negative balance?
   Add a test that documents your decision before changing the behaviour.

---

### Exercise 3 – Transaction filtering

> **Goal:** callers can query an account's history by transaction type.

1. **Red** – Write a failing test:
   ```python
   def test_get_deposits_returns_only_deposit_transactions():
       account = Account("ACC-Y", "Dana")
       account.deposit(100.0)
       account.withdraw(30.0)
       account.deposit(50.0)
       deposits = account.get_transactions(type=TransactionType.DEPOSIT)
       assert len(deposits) == 2
   ```
2. **Green** – Add the optional `type` filter to `Account.get_transactions`.
3. **Refactor** – Consider whether the filter belongs on `Account` or could
   be a standalone helper function.

---

### Exercise 4 – Architectural evolution (safe strangler-fig)

> **Goal:** extract a `LedgerEntry` value object and replace the plain list
> inside `Account` with a `Ledger` class — **without breaking any existing
> tests**.

1. Create `banking/ledger.py` with a `Ledger` class that wraps a list of
   `Transaction` objects.
2. Replace `self._transactions: list[Transaction]` in `Account` with a
   `Ledger` instance.
3. Run `pytest` after every small change.  All 35 original tests must stay
   green throughout the refactor.

---

## Key TDD principles illustrated

* **One failing test at a time** – never write more production code than
  needed to make the current red test green.
* **Triangulation** – use multiple tests to drive out the general solution
  (see `TestDeposit` for an example).
* **Behaviour, not implementation** – tests call the public API only;
  internal details (`_balance`, `_transactions`) are never asserted directly.
* **Fast feedback** – the test suite runs in < 1 second even as it grows.

---

## Licence

[MIT](LICENSE)
