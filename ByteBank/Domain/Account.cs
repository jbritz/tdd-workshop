namespace ByteBank.Domain
{
    /// <summary>
    /// Aggregate Root representing a bank account.
    /// All invariants are enforced here.
    /// </summary>
    public sealed class Account
    {
        private readonly List<Transaction> _transactions = new();

        public Guid Id { get; }
        public string OwnerName { get; }
        public AccountPlan Plan { get; }

        public IReadOnlyCollection<Transaction> Transactions => _transactions.AsReadOnly();

        /// <summary>
        /// Balance is derived from transactions.
        /// No state duplication.
        /// </summary>
        public Money Balance =>
            _transactions.Aggregate(new Money(0), (balance, tx) =>
                tx.Type is TransactionType.Withdrawal or TransactionType.TransferOut or TransactionType.Fee
                    ? balance - tx.Amount
                    : balance + tx.Amount);

        public Account(Guid id, string ownerName, AccountPlan plan)
        {
            if (string.IsNullOrWhiteSpace(ownerName))
                throw new ArgumentException("Owner name required.");

            Id = id;
            OwnerName = ownerName;
            Plan = plan;
        }

        /// <summary>
        /// Adds a deposit transaction to the account at the specified date and time.
        /// </summary>
        /// <param name="amount">The amount to deposit. Must be greater than zero.</param>
        /// <param name="at">The date and time when the deposit is made.</param>
        /// <exception cref="InvalidOperationException">Thrown if <paramref name="amount"/> is less than or equal to zero.</exception>
        public void Deposit(Money amount, DateTimeOffset at)
        {
            if (amount.Amount <= 0)
                throw new InvalidOperationException("Deposit must be greater than zero.");

            _transactions.Add(new Transaction(at, TransactionType.Deposit, amount, "Deposit"));
        }

        /// <summary>
        /// Records a transfer of funds out of the account to another account.
        /// </summary>
        /// <param name="amount">The amount of money to transfer. Must be less than or equal to the current account balance.</param>
        /// <param name="at">The date and time when the transfer occurs.</param>
        /// <param name="toAccountId">The unique identifier of the account receiving the transferred funds.</param>
        /// <exception cref="InvalidOperationException">Thrown when the account does not have sufficient funds to complete the transfer.</exception>
        public void TransferOut(Money amount, DateTimeOffset at, Guid toAccountId)
        {
            if (Balance.Amount < amount.Amount)
                throw new InvalidOperationException("Insufficient funds.");

            _transactions.Add(new Transaction(at, TransactionType.TransferOut, amount, $"Transfer to {toAccountId}"));
        }

        /// <summary>
        /// Records an incoming transfer of funds from another account at the specified time.
        /// </summary>
        /// <param name="amount">The amount of money to be transferred into the account. Must be a positive value.</param>
        /// <param name="at">The date and time when the transfer occurs.</param>
        /// <param name="fromAccountId">The unique identifier of the account from which the funds are transferred.</param>
        public void TransferIn(Money amount, DateTimeOffset at, Guid fromAccountId)
        {
            _transactions.Add(new Transaction(at, TransactionType.TransferIn, amount, $"Transfer from {fromAccountId}"));
        }

        /// <summary>
        /// Applies a fee transaction to the account with the specified amount, date, and description.
        /// </summary>
        /// <param name="amount">The monetary value of the fee to apply. Must not exceed the current account balance.</param>
        /// <param name="at">The date and time when the fee is applied.</param>
        /// <param name="description">A description of the fee transaction. Used for record-keeping and audit purposes.</param>
        /// <exception cref="InvalidOperationException">Thrown when the specified fee amount exceeds the current account balance.</exception>
        public void ApplyFee(Money amount, DateTimeOffset at, string description)
        {
            if (Balance.Amount < amount.Amount)
                throw new InvalidOperationException("Insufficient funds for fee.");

            _transactions.Add(new Transaction(at, TransactionType.Fee, amount, description));
        }

        public void Withdraw(Money amount, DateTimeOffset date)
        {
            if (amount.Amount < 0)
                throw new InvalidOperationException("Negative amounts are not allowed");
            if(Balance.Amount < amount.Amount)
                throw new InvalidOperationException("Insufficient funds");

            _transactions.Add(new Transaction(date, TransactionType.Withdrawal, amount, "Withdrawal"));
        }
    }
}
