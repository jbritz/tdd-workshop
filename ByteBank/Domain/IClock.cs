namespace ByteBank.Domain
{
    /// <summary>
    /// Abstraction for time to keep domain testable.
    /// </summary>
    public interface IClock
    {
        DateTimeOffset UtcNow { get; }
    }
}
