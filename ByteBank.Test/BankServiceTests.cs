using ByteBank.Application;
using ByteBank.Domain;
using ByteBank.Infrastructure;
using FluentAssertions;

namespace ByteBank.Test
{
    public class BankServiceTests
    {
        private class FakeClock : IClock
        {
            public DateTimeOffset UtcNow { get; set; } = DateTimeOffset.UtcNow;
        }

        [Fact]
        public async Task Transfer_WhenFundsAvailable_TransfersAmountBetweenAccounts()
        {
            var repo = new InMemoryAccountRepository();
            var clock = new FakeClock();

            var fromAccount = new Account(Guid.NewGuid(), "Alice", AccountPlan.Basic);
            var toAccount = new Account(Guid.NewGuid(), "Bob", AccountPlan.Basic);

            fromAccount.Deposit(new Money(100m), clock.UtcNow);

            repo.Seed(fromAccount);
            repo.Seed(toAccount);

            var service = new BankService(repo, clock);

            await service.Transfer(fromAccount.Id, toAccount.Id, new Money(30m));

            var updatedFrom = await repo.Get(fromAccount.Id, CancellationToken.None);
            var updatedTo = await repo.Get(toAccount.Id, CancellationToken.None);

            updatedFrom!.Balance.Should().Be(new Money(100m - 30m - 5.00m));
            updatedTo!.Balance.Should().Be(new Money(30m));
        }

        [Fact]
        public async Task Withdraw_WhenFundsAvailable_FeeAmountShouldApply()
        {
            // Arrange
            var repo = new InMemoryAccountRepository();
            var clock = new FakeClock();
            var startingBalance = new Money(100m);
            var withdrawalAmount = new Money(30m);
            var transactionFee = new Money(2.50m);
            var account = new Account(Guid.NewGuid(), "Alice", AccountPlan.Basic);
            account.Deposit(startingBalance, clock.UtcNow);
            repo.Seed(account);

            // Account
            var service = new BankService(repo, clock);
            await service.Withdraw(account.Id, withdrawalAmount);

            // Assert
            var totalToBeReduced = withdrawalAmount + transactionFee;
            var expectedBalance = startingBalance - totalToBeReduced;
            var updatedAccount = await repo.Get(account.Id, CancellationToken.None);
            updatedAccount!.Balance.Should().Be(expectedBalance);
        }
    }
}