USE WmsDatabase;
GO

-- 1. Заполнение Products (12 транспортных коробов)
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
ELSE
BEGIN
    PRINT 'Products table is not empty, skipping.';
END
GO

-- 2. Заполнение Printers
IF (SELECT COUNT(*) FROM Printers) = 0
BEGIN
    INSERT INTO Printers (PrinterNumber) VALUES
    ('PRN-01'),
    ('PRN-02'),
    ('PRN-03');
    PRINT 'Printers seeded successfully.';
END
ELSE
BEGIN
    PRINT 'Printers table is not empty, skipping.';
END
GO

-- 3. Заполнение Docks
IF (SELECT COUNT(*) FROM Docks) = 0
BEGIN
    INSERT INTO Docks (Code, Direction, IsUrgent) VALUES
    ('IN-01', 'Receiving', 0),
    ('IN-02', 'Receiving', 0),
    ('IN-03', 'Receiving', 0),
    ('IN-04', 'Receiving', 0),
    ('IN-05', 'Receiving', 0),
    ('IN-06', 'Receiving', 1), -- Срочный
    ('OUT-01', 'Shipping', 0),
    ('OUT-02', 'Shipping', 0),
    ('OUT-03', 'Shipping', 0),
    ('OUT-04', 'Shipping', 0),
    ('OUT-05', 'Shipping', 0),
    ('OUT-06', 'Shipping', 1); -- Срочный
    PRINT 'Docks seeded successfully.';
END
ELSE
BEGIN
    PRINT 'Docks table is not empty, skipping.';
END
GO

-- 4. Заполнение DockLines (по 4 линии A, B, C, D на каждый док)
IF (SELECT COUNT(*) FROM DockLines) = 0
BEGIN
    INSERT INTO DockLines (DockID, Code, Capacity)
    SELECT d.ID, l.Code, 8
    FROM Docks d
    CROSS JOIN (VALUES ('A'), ('B'), ('C'), ('D')) l(Code);
    PRINT 'DockLines seeded successfully.';
END
ELSE
BEGIN
    PRINT 'DockLines table is not empty, skipping.';
END
GO

-- Проверка
SELECT 'Products' AS TableName, COUNT(*) AS RowCount FROM Products
UNION ALL
SELECT 'Printers', COUNT(*) FROM Printers
UNION ALL
SELECT 'Docks', COUNT(*) FROM Docks
UNION ALL
SELECT 'DockLines', COUNT(*) FROM DockLines;
GO
