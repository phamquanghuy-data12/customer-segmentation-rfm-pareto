let
    Source = Excel.Workbook(File.Contents("<ProjectFolder>\data\RFM_Ranking.xlsx"), null, true),
    RFM_Segment_Sheet = Source{[Item="RFM_Segment",Kind="Sheet"]}[Data],
    #"Changed Type" = Table.TransformColumnTypes(RFM_Segment_Sheet,{{"Column1", type text}, {"Column2", type text}}),
    #"Promoted Headers" = Table.PromoteHeaders(#"Changed Type", [PromoteAllScalars=true]),
    #"Added Index" = Table.AddIndexColumn(#"Promoted Headers", "Index", 1, 1, Int64.Type),
    #"Split Column by Delimiter" = Table.ExpandListColumn(Table.TransformColumns(#"Added Index", {{"Scores", Splitter.SplitTextByDelimiter(",", QuoteStyle.Csv), let itemType = (type nullable text) meta [Serialized.Text = true] in type {itemType}}}), "Scores"),
    #"Changed Type2" = Table.TransformColumnTypes(#"Split Column by Delimiter",{{"Scores", Int64.Type}})
in
    #"Changed Type2"
