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

            account.Deposit(new Money(100m), now);

            account.Balance.Should().Be(new Money(100m));
        }

        // Method_Scenario_ExpectedResult
        // Arrange - We build the world
        // Act 
        // Assert

        //Success
        //Withdraw amount exceeds balance
        //WhenNegativeAmount
        //Zero withdrawal amount

        [Fact]
        public void Withdraw_WhenSufficientFundsAvailable_DecreasedBalance()
        {
            // Arrange
            var now = DateTimeOffset.UtcNow;
            var account = new Account(Guid.NewGuid(), "Bruce", AccountPlan.Basic);
            var startingBalance = new Money(100m);
            var withdrawAmount = new Money(50m);
            account.Deposit(startingBalance, now);

            // Act
            account.Withdraw(withdrawAmount, now);

            // Assert
            var balanceShouldBe = startingBalance - withdrawAmount;
            account.Balance.Should().Be(balanceShouldBe);
        }

        [Fact]
        public void Withdraw_WhenInSufficientFunds_ThrowsException()
        {
            // Arrange
            var now = DateTimeOffset.UtcNow;
            var account = new Account(Guid.NewGuid(), "Bruce", AccountPlan.Basic);
            var startingBalance = 50m;
            var withdrawAmount = 100m;
            account.Deposit(new Money(startingBalance), now);

            // Act
            Action act = ()=> account.Withdraw(new Money(withdrawAmount), now);

            // Assert
            act.Should().Throw<InvalidOperationException>();
        }

        [Fact]
        public void Withdraw_WhenNegativeAmount_ThrowsException()
        {
            // Arrange
            var now = DateTimeOffset.UtcNow;
            var account = new Account(Guid.NewGuid(), "Bruce", AccountPlan.Basic);
            var startingBalance = 100m;
            var withdrawAmount = -10m;
            account.Deposit(new Money(startingBalance), now);

            // Act
            Action act = () => account.Withdraw(new Money(withdrawAmount), now);

            // Assert
            act.Should().Throw<InvalidOperationException>();
        }
    }
}