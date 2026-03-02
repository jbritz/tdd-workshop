namespace ByteBank.Domain;

/// <summary>
/// Abstraction for account persistence.
/// Allows testing without database.
/// </summary>
public interface IAccountRepository
{
    Task<Account?> Get(Guid id, CancellationToken ct);
    Task Save(Account account, CancellationToken ct);
}