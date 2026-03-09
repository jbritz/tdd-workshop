using ByteBank.Domain;

namespace ByteBank.Application
{
    /// <summary>
    /// Application service orchestrating use cases.
    /// Contains intentionally simple fee logic for later refactoring.
    /// </summary>
    public sealed class BankService(IAccountRepository repository, IClock clock)
    {
        /// <summary>
        /// Deposits the specified amount into the account identified by the given account ID.
        /// </summary>
        /// <param name="accountId">The unique identifier of the account to which the deposit will be made.</param>
        /// <param name="amount">The amount of money to deposit into the account. Must be a positive value.</param>
        /// <param name="ct">A cancellation token that can be used to cancel the deposit operation.</param>
        /// <returns>A task that represents the asynchronous deposit operation.</returns>
        /// <exception cref="InvalidOperationException">Thrown if the account specified by accountId does not exist.</exception>
        public async Task Deposit(Guid accountId, Money amount, CancellationToken ct = default)
        {
            var account = await repository.Get(accountId, ct)
                          ?? throw new InvalidOperationException("Account not found.");

            account.Deposit(amount, clock.UtcNow);
            await repository.Save(account, ct);
        }

        /// <summary>
        /// Transfers the specified amount from one account to another asynchronously.
        /// </summary>
        /// <remarks>If the source account uses the Basic plan, a transfer fee is applied automatically.
        /// Both accounts are updated and saved as part of the operation.</remarks>
        /// <param name="fromId">The unique identifier of the account to transfer funds from. Must reference an existing account.</param>
        /// <param name="toId">The unique identifier of the account to transfer funds to. Must reference an existing account.</param>
        /// <param name="amount">The amount of money to transfer. Must be a positive value.</param>
        /// <param name="ct">A cancellation token that can be used to cancel the transfer operation.</param>
        /// <returns>A task that represents the asynchronous transfer operation.</returns>
        /// <exception cref="InvalidOperationException">Thrown if either the source or destination account does not exist.</exception>
        public async Task Transfer(Guid fromId, Guid toId, Money amount, CancellationToken ct = default)
        {
            var from = await repository.Get(fromId, ct)
                       ?? throw new InvalidOperationException("From account not found.");

            var to = await repository.Get(toId, ct)
                     ?? throw new InvalidOperationException("To account not found.");

            from.TransferOut(amount, clock.UtcNow, toId);
            to.TransferIn(amount, clock.UtcNow, fromId);

            if (from.Plan == AccountPlan.Basic)
            {
                from.ApplyFee(new Money(5.00m), clock.UtcNow, "Basic transfer fee");
            }

            await repository.Save(from, ct);
            await repository.Save(to, ct);
        }

        public async Task Withdraw(Guid accountId, Money amount, CancellationToken ct = default)
        {
            var account = await repository.Get(accountId, ct)
                          ?? throw new InvalidOperationException("Account not found.");

            if (account.Plan == AccountPlan.Basic)
            {
                account.ApplyFee(new Money(2.50m), clock.UtcNow, "Basic withdrawal fee");
            }

            account.Withdraw(amount, clock.UtcNow);
            await repository.Save(account, ct);
        }
    }
}