namespace ByteBank.Domain
{
    /// <summary>
    /// Represents a single financial transaction.
    /// </summary>
    public sealed record Transaction(
        DateTimeOffset At,
        TransactionType Type,
        Money Amount,
        string Description
    );

    public enum TransactionType
    { 
        Deposit,
        Withdrawal,
        TransferIn,
        TransferOut,
        Fee
    }
}
