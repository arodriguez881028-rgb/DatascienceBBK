1. Obtén los clientes de brasil

SELECT *
FROM customers
WHERE Country = "Brazil";

2. Obtén los empleados que son agentes de ventas

SELECT *
FROM Employees
WHERE Title = 'Sales Support Agent';

3. Obtén las canciones de ‘AC/DC’
SELECT *
FROM artists
WHERE Name = "AC/DC";


4. Obtén los campos de los clientes que no sean de USA: Nombre completo, ID, País
SELECT CustomerId, FirstName, LastName, Country
FROM customers
WHERE Country <> 'USA';

5. Obtén los empleados que son agentes de ventas: Nombre completo, Dirección
(Ciudad, Estado, País) y email
 
SELECT FirstName, LastName, AddreSs, City, Country, State, Email
FROM employees
WHERE Title = 'Sales Support Agent';


6. Obtén una lista con los países no repetidos a los que se han emitido facturas

SELECT DISTINCT BillingCountry
FROM invoices;


7. Obtén una lista con los estados de USA no repetidos de donde son los clientes y
cuántos clientes en cada uno.

SELECT state, COUNT(*) AS num_clientes
FROM customers
WHERE Country = "USA"
GROUP BY State
ORDER BY num_clientes asc;


8. Cuántos artículos tiene la factura 37
SELECT COUNT(*) AS num_articulos
FROM invoice_items
WHERE InvoiceId = 37;
4


9. Cuántas canciones tiene ‘AC/DC’
SELECT COUNT(*) AS num_canciones_ACDC
FROM tracks AS t
JOIN albums  al ON al.AlbumId  = t.AlbumId
JOIN artists ar ON ar.ArtistId = al.ArtistId
WHERE ar.Name = 'AC/DC';


10. Cuántos artículos tiene cada factura
SELECT InvoiceId, SUM(Quantity)AS "N Articulos"
FROM invoice_items AS ii 
GROUP BY InvoiceId;

11. Cuántas facturas hay de cada país
SELECT BillingCountry, COUNT(InvoiceId)AS "Total Factruas"
FROM invoices AS i 
GROUP BY BillingCountry


12. Cuántas facturas ha habido en 2009 y 2011


13. Cuántas facturas ha habido entre 2009 y 2011


14. Cuántas clientes hay de España y de Brasil


15. Obtén las canciones que su título empieza por ‘You’
