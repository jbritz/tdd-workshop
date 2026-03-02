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

            fromAccount.Deposit(100m, clock.UtcNow);

            repo.Seed(fromAccount);
            repo.Seed(toAccount);

            var service = new BankService(repo, clock);

            await service.Transfer(fromAccount.Id, toAccount.Id, 30m);

            var updatedFrom = await repo.Get(fromAccount.Id, CancellationToken.None);
            var updatedTo = await repo.Get(toAccount.Id, CancellationToken.None);

            updatedFrom!.Balance.Should().Be(100m - 30m - 5.00m);
            updatedTo!.Balance.Should().Be(30m);
        }
    }
}