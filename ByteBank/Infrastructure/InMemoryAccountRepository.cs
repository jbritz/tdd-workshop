using ByteBank.Domain;

namespace ByteBank.Infrastructure
{
    /// <summary>
    /// Simple in-memory repository for testing and demo purposes.
    /// Not production-ready.
    /// </summary>
    public sealed class InMemoryAccountRepository : IAccountRepository
    {
        private readonly Dictionary<Guid, Account> _store = new();

        public Task<Account?> Get(Guid id, CancellationToken ct)
            => Task.FromResult(_store.GetValueOrDefault(id));

        public Task Save(Account account, CancellationToken ct)
        {
            _store[account.Id] = account;
            return Task.CompletedTask;
        }

        public void Seed(Account account)
            => _store[account.Id] = account;
    }
}
