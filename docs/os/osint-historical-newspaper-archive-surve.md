# Osint Historical Newspaper Archive Surve

<!-- drafted by the CIOS dev queue (job #1366, model tier mid); merged on green CI, reported -->
## OSINT Historical Newspaper Archive Survey Design

The survey targets digitized newspaper collections to establish the Thiokol Bristol facility closure date and employment trajectory. Primary sources include Newspapers.com, GenealogyBank, Chronicling America, and state library microfilm indexes for Tennessee publications between 1985 and 2005. Search queries combine facility identifiers - "Thiokol Bristol," "Thiokol Chemical Bristol," "Holston Army Ammunition Plant Thiokol" - with closure markers: "layoff," "closure," "shutdown," "reduction in force," "plant closing."

Employment figures are extracted from three article classes: (1) expansion or contract award announcements citing headcount, (2) WARN Act notices or state labor department filings quoted in local reporting, (3) retrospective features or obituaries referencing peak workforce. Each data point is logged with publication name, date, page, byline, and quoted text. Conflicting figures are flagged for cross-reference against Tennessee Department of Labor ES-202 reports and EPA TRI facility records.

The survey proceeds in two passes. Pass one indexes all hits across the date range, capturing raw counts and phrasing. Pass two validates the highest-confidence closure announcement - typically a front-page story quoting plant management or union officials - and correlates it with the last WARN notice date. Output is a timeline table: date, source, employment figure, event type, confidence score. Gaps exceeding six months trigger targeted microfilm requests at the Tennessee State Library and Archives. The deliverable is a machine-readable CSV and a one-page narrative summary citing the five strongest sources for the closure date and the three strongest for peak employment.
