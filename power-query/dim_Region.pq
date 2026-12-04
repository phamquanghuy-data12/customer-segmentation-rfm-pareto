let
    Source = Csv.Document(File.Contents("<ProjectFolder>\data\Region.csv"),[Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"RegionCode", type text}, {"City", type text}, {"State", type text}, {"Country", type text}, {"Countrylatitude", type number}, {"Countrylongitude", type number}, {"Region", type text}, {"Market", type text}})
in
    #"Changed Type"
