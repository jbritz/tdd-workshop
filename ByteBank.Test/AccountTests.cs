using FluentAssertions;
using ByteBank.Domain;

namespace ByteBank.Test
{
    public class AccountTests
    {
        [Fact]
        public void Deposit_WithPositiveAmount_IncreasesBalance()
        {
            var now = DateTimeOffset.UtcNow;
            var account = new Account(Guid.NewGuid(), "Alice", AccountPlan.Basic);

            account.Deposit(100m, now);

            account.Balance.Should().Be(100m);
        }
    }
}