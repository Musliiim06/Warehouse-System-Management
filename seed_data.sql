USE WmsDatabase;
GO

-- ==========================================
-- 1. СЕТКА ЯЧЕЕК СКЛАДА (3 600 АДРЕСОВ)
-- ==========================================
IF (SELECT COUNT(*) FROM StorageLocations) = 0
BEGIN
    WITH 
    Aisles AS (
        SELECT RIGHT('0' + CAST(n AS VARCHAR(2)), 2) AS Aisle 
        FROM (VALUES (1),(2),(3),(4),(5),(6),(7),(8),(9),(10)) t(n)
    ),
    Racks AS (
        SELECT RIGHT('0' + CAST(n AS VARCHAR(2)), 2) AS Rack 
        FROM (VALUES 
            (1),(2),(3),(4),(5),(6),(7),(8),(9),(10),
            (11),(12),(13),(14),(15),(16),(17),(18),(19),(20),
            (21),(22),(23),(24),(25),(26),(27),(28),(29),(30),
            (31),(32),(33),(34),(35),(36),(37),(38),(39),(40)
        ) t(n)
    ),
    Cells AS (
        SELECT Code AS Cell FROM (VALUES ('A'),('B'),('C')) t(Code)
    ),
    Shelves AS (
        SELECT RIGHT('0' + CAST(n AS VARCHAR(2)), 2) AS Shelf 
        FROM (VALUES (1),(2),(3)) t(n)
    )
    INSERT INTO StorageLocations (Aisle, Rack, Cell, Shelf, VerificationCode)
    SELECT 
        a.Aisle, 
        r.Rack, 
        c.Cell, 
        s.Shelf, 
        RIGHT('00' + CAST(ABS(CHECKSUM(NEWID())) % 900 + 100 AS VARCHAR(3)), 3) AS VerificationCode
    FROM Aisles a
    CROSS JOIN Racks r
    CROSS JOIN Cells c
    CROSS JOIN Shelves s;

    PRINT '3,600 StorageLocations generated successfully.';
END
ELSE
BEGIN
    PRINT 'StorageLocations table is not empty, skipping.';
END
GO

-- ==========================================
-- 2. ТОВАРЫ (PRODUCTS)
-- ==========================================
IF (SELECT COUNT(*) FROM Products) = 0
BEGIN
    INSERT INTO Products (SKU, Name, Length_cm, Width_cm, Height_cm, Volume_cm3, Weight_kg, MinPickingQty) VALUES
    ('4601234567890', N'Сок Яблочный 1л (Короб 12 шт)', 30.00, 23.00, 21.00, 14490.00, 12.80, 10),
    ('4601234567891', N'Вода Минеральная 1.5л (Упак 6 шт)', 27.00, 18.00, 32.00, 15552.00, 9.40, 15),
    ('4601234567892', N'Молоко Простоквашино 1л (Короб 12 шт)', 34.00, 26.00, 24.00, 21216.00, 12.70, 10),
    ('4601234567893', N'Масло Подсолнечное 1л (Короб 15 шт)', 40.00, 25.00, 28.00, 28000.00, 14.50, 8),
    ('4601234567894', N'Мука Пшеничная 2кг (Упак 6 шт)', 30.00, 28.00, 22.00, 18480.00, 12.40, 10),
    ('4601234567895', N'Сахар-песок 1кг (Упак 10 шт)', 40.00, 25.00, 16.00, 16000.00, 10.30, 12),
    ('4601234567896', N'Макароны Barilla 500г (Короб 24 шт)', 40.00, 30.00, 20.00, 24000.00, 12.50, 10),
    ('4601234567897', N'Рис Увелка 800г (Короб 10 шт)', 32.00, 25.00, 19.00, 15200.00, 8.40, 15),
    ('4601234567898', N'Крупа Гречневая 800г (Короб 10 шт)', 32.00, 25.00, 19.00, 15200.00, 8.40, 15),
    ('4601234567899', N'Чай Greenfield 100пак (Короб 20 шт)', 40.00, 30.00, 17.00, 20400.00, 5.30, 8),
    ('4601234567805', N'Кофе Jacobs 250г (Короб 12 шт)', 28.00, 19.00, 17.00, 9044.00, 3.50, 10),
    ('4601234567812', N'Шоколад Alpen Gold (Короб 25 шт)', 20.00, 17.00, 10.00, 3400.00, 2.30, 20);
    PRINT 'Products seeded successfully.';
END
GO

-- ==========================================
-- 3. ПРИНТЕРЫ И ДОКИ
-- ==========================================
IF (SELECT COUNT(*) FROM Printers) = 0
BEGIN
    INSERT INTO Printers (PrinterNumber) VALUES ('PRN-01'), ('PRN-02'), ('PRN-03');
END
GO

IF (SELECT COUNT(*) FROM Docks) = 0
BEGIN
    INSERT INTO Docks (Code, Direction, IsUrgent) VALUES
    ('IN-01', 'Receiving', 0), ('IN-02', 'Receiving', 0), ('IN-03', 'Receiving', 0),
    ('IN-04', 'Receiving', 0), ('IN-05', 'Receiving', 0), ('IN-06', 'Receiving', 1),
    ('OUT-01', 'Shipping', 0), ('OUT-02', 'Shipping', 0), ('OUT-03', 'Shipping', 0),
    ('OUT-04', 'Shipping', 0), ('OUT-05', 'Shipping', 0), ('OUT-06', 'Shipping', 1);
END
GO

IF (SELECT COUNT(*) FROM DockLines) = 0
BEGIN
    INSERT INTO DockLines (DockID, Code, Capacity)
    SELECT d.id, l.Code, 8
    FROM Docks d
    CROSS JOIN (VALUES ('A'), ('B'), ('C'), ('D')) l(Code);
END
GO

-- ==========================================
-- 4. ТЕСТОВЫЕ СМЕНЫ И ЗАКАЗЫ (SHIFTS & ORDERS)
-- ==========================================
IF (SELECT COUNT(*) FROM Shifts) = 0
BEGIN
    INSERT INTO Shifts (ShiftType, Date, DurationHours) VALUES
    ('Day', GETDATE(), 8.00),
    ('Night', GETDATE(), 8.00);
END
GO

IF (SELECT COUNT(*) FROM StoreOrders) = 0
BEGIN
    INSERT INTO StoreOrders (StoreNumber, OrderDate, Status) VALUES
    (1, GETDATE(), 'New'),
    (2, GETDATE(), 'New'),
    (3, GETDATE(), 'In Progress');
END
GO

-- ==========================================
-- СВОДНЫЙ ОТЧЕТ
-- ==========================================
SELECT 'StorageLocations' AS TableName, COUNT(*) AS RowCount FROM StorageLocations
UNION ALL SELECT 'Products', COUNT(*) FROM Products
UNION ALL SELECT 'Printers', COUNT(*) FROM Printers
UNION ALL SELECT 'Docks', COUNT(*) FROM Docks
UNION ALL SELECT 'DockLines', COUNT(*) FROM DockLines
UNION ALL SELECT 'Shifts', COUNT(*) FROM Shifts
UNION ALL SELECT 'StoreOrders', COUNT(*) FROM StoreOrders;
GO