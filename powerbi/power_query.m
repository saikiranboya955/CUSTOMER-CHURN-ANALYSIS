// ============================================================================
// Telco Customer Churn — Original Power Query M Script
// Author  : SAI KIRAN BOYA (saikiranboya955)
// Source  : data/processed/telco_churn_cleaned.csv (update file path on refresh)
// ============================================================================

let
    CsvPath = "D:\CUSTOMER CHURN ANALYSIS\data\processed\telco_churn_cleaned.csv",
    RawSource = Csv.Document(File.Contents(CsvPath), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(RawSource, [PromoteAllScalars=true]),
    TypedTable = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"customerID", type text},
            {"gender", type text},
            {"SeniorCitizen", Int64.Type},
            {"SeniorCitizenLabel", type text},
            {"Partner", type text},
            {"Dependents", type text},
            {"tenure", Int64.Type},
            {"TenureGroup", type text},
            {"PhoneService", type text},
            {"MultipleLines", type text},
            {"InternetService", type text},
            {"OnlineSecurity", type text},
            {"OnlineBackup", type text},
            {"DeviceProtection", type text},
            {"TechSupport", type text},
            {"StreamingTV", type text},
            {"StreamingMovies", type text},
            {"Contract", type text},
            {"PaperlessBilling", type text},
            {"PaymentMethod", type text},
            {"MonthlyCharges", type number},
            {"TotalCharges", type number},
            {"ServiceCount", Int64.Type},
            {"HasSecurityAddon", type text},
            {"IsAutoPay", type text},
            {"AvgMonthlyCharge", type number},
            {"ChargeBand", type text},
            {"Churn", type text},
            {"ChurnFlag", Int64.Type}
        }
    ),
    AddTenureSort = Table.AddColumn(
        TypedTable,
        "TenureSort",
        each if [TenureGroup] = "0-12m" then 1
             else if [TenureGroup] = "13-24m" then 2
             else if [TenureGroup] = "25-36m" then 3
             else if [TenureGroup] = "37-48m" then 4
             else if [TenureGroup] = "49-60m" then 5
             else 6,
        Int64.Type
    ),
    AddChargeSort = Table.AddColumn(
        AddTenureSort,
        "ChargeBandSort",
        each if [ChargeBand] = "Low (<$35)" then 1
             else if [ChargeBand] = "Standard ($35-$70)" then 2
             else if [ChargeBand] = "High ($70-$90)" then 3
             else 4,
        Int64.Type
    )
in
    AddChargeSort
