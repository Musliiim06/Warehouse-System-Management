IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'WmsDatabase')
BEGIN
    CREATE DATABASE WmsDatabase;
END
GO

USE WmsDatabase;
GO

-- 1. Таблица ячеек хранения
IF OBJECT_ID('StorageLocations', 'U') IS NULL
CREATE TABLE StorageLocations (
    id INT IDENTITY(1,1) PRIMARY KEY,
    Aisle VARCHAR(2) NOT NULL,
    Rack VARCHAR(2) NOT NULL,
    Cell VARCHAR(1) NOT NULL,
    Shelf VARCHAR(2) NOT NULL,
    VerificationCode VARCHAR(3) NOT NULL
);

-- 2. Таблица товаров
IF OBJECT_ID('Products', 'U') IS NULL
CREATE TABLE Products (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    SKU NVARCHAR(50) NOT NULL,
    Name NVARCHAR(255) NOT NULL,
    Length_cm DECIMAL(10,2),
    Width_cm DECIMAL(10,2),
    Height_cm DECIMAL(10,2),
    Volume_cm3 DECIMAL(10,2),
    Weight_kg DECIMAL(10,2),
    MinPickingQty INT
);

-- 3. Таблица принтеров
IF OBJECT_ID('Printers', 'U') IS NULL
CREATE TABLE Printers (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    PrinterNumber NVARCHAR(50) NOT NULL
);

-- 4. Таблица доков
IF OBJECT_ID('Docks', 'U') IS NULL
CREATE TABLE Docks (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    Code NVARCHAR(20) NOT NULL,
    Direction NVARCHAR(20) NOT NULL,
    IsUrgent BIT NOT NULL DEFAULT 0
);

-- 5. Таблица линий доков
IF OBJECT_ID('DockLines', 'U') IS NULL
CREATE TABLE DockLines (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    DockID INT NOT NULL FOREIGN KEY REFERENCES Docks(ID),
    Code NVARCHAR(10) NOT NULL,
    Capacity INT NOT NULL DEFAULT 8
);
GO