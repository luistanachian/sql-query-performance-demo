-- SQL Server translation, illustrative only. Not executed or benchmarked here.
-- Assumes Orders(OrderId, CustomerId, Status, CreatedAt, TotalCents) in dbo.
-- Use representative workload, actual execution plans and STATISTICS IO/TIME
-- to evaluate whether creating this index is appropriate on your own system.
CREATE NONCLUSTERED INDEX IX_Orders_Lookup
ON dbo.Orders (CustomerId, Status, CreatedAt DESC, OrderId DESC)
INCLUDE (TotalCents);
GO
DECLARE @CustomerId int = 42, @Status varchar(20) = 'paid', @FromDate date = '2024-06-01';
SET STATISTICS IO ON;
SET STATISTICS TIME ON;
SELECT TOP (30) CreatedAt, OrderId, TotalCents
FROM dbo.Orders
WHERE CustomerId = @CustomerId AND Status = @Status AND CreatedAt >= @FromDate
ORDER BY CreatedAt DESC, OrderId DESC;
SET STATISTICS TIME OFF;
SET STATISTICS IO OFF;
