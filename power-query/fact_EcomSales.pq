let
    Source = Csv.Document(File.Contents("<ProjectFolder>\data\EcomSales.csv"),[Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"RowID", Int64.Type}, {"OrderID", type text}, {"OrderDate", type date}, {"CustomerID", type text}, {"Segment", type text}, {"RegionCode", type text}, {"ProductCode", type text}, {"Quantity", Int64.Type}, {"Sales", Int64.Type}, {"Discount", Int64.Type}, {"Profit", type number}})
in
    #"Changed Type"
