let
    Source = Excel.Workbook(File.Contents("<ProjectFolder>\data\RFM_Ranking.xlsx"), null, true),
    RFM_Tips_Sheet = Source{[Item="RFM_Tips",Kind="Sheet"]}[Data],
    #"Promoted Headers" = Table.PromoteHeaders(RFM_Tips_Sheet, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{"Segment", type text}, {"Description", type text}, {"Recommendations/Tips", type text}, {"Column4", type any}, {"Column5", type any}, {"Column6", type any}, {"Column7", type any}, {"Column8", type any}, {"Column9", type any}, {"Column10", type any}, {"Column11", type any}, {"Column12", type any}, {"Column13", type any}, {"Column14", type any}, {"Column15", type any}, {"Column16", type any}, {"Column17", type any}, {"Column18", type any}, {"Column19", type any}, {"Column20", type any}, {"Column21", type any}, {"Column22", type any}, {"Column23", type any}, {"Column24", type any}, {"Column25", type any}, {"Column26", type any}}),
    #"Filtered Rows" = Table.SelectRows(#"Changed Type", each ([Segment] <> null)),
    #"Removed Other Columns" = Table.SelectColumns(#"Filtered Rows",{"Segment", "Description", "Recommendations/Tips"})
in
    #"Removed Other Columns"
