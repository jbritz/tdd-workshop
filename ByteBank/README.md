# 🏦 Session 2 – Introducing Account Plans & Withdrawal Fees

## Context

In Session 1 we implemented:

- Deposit
- Withdraw
- Basic account withdrawal fee (hard-coded in `BankService`)

Currently the system only supports **Basic** accounts.

The bank now wants to introduce **multiple account plans**, each with different withdrawal fee rules.

Your job is to:

1. Write tests first.
2. Make them pass.
3. Improve the design.
4. Keep all tests green while refactoring.

---

# 🧾 New Business Requirement

The bank wants to support three account plans:

- **Basic**
- **Gold**
- **Business**

Each plan has a different withdrawal fee structure.

---

# 💰 Withdrawal Fee Rules

## Basic Plan
- Flat withdrawal fee of **2.50**
- Fee applies on every successful withdrawal.

## Gold Plan
- No withdrawal fee.

## Business Plan
- Withdrawal fee is **1% of withdrawal amount**
- Minimum fee: **2.00**

Examples:
- Withdraw 100.00 → Fee = 1.00 → minimum applies → 2.00
- Withdraw 500.00 → Fee = 5.00
- Withdraw 1,000.00 → Fee = 10.00

---

# 📌 Acceptance Criteria

When a withdrawal is successful:

- The withdrawal amount must reduce the balance.
- The correct fee must be applied based on the account plan.
- The fee must be recorded as a separate transaction.
- No fee should be applied if the withdrawal itself fails.

---

# 🧪 Required Tests (Write These First)

You must write tests BEFORE implementing changes.