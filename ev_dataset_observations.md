URBIX - EV Dataset Investigation
Dataset Information
Dataset Name: Electric Vehicle (EV) Charging Data - Municipal Lots and Garages
Source: NYC Open Data — New York City Department of Transportation (DOT)
Dataset ID: kj7g-u4gp
Dataset URL: https://data.cityofnewyork.us/Transportation/Electric-Vehicle-EV-Charging-Data-Municipal-Lots-a/kj7g-u4gp
Description: Records location and usage information for EV chargers installed at New York City municipal parking lots and garages. The chargers are part of the city's PlugNYC public charging network.
Dataset Structure
Total Records: Approximately 259,000 rows (as reported on the dataset's About page; this may change because the dataset is updated daily).
Total Columns: 15
Each row represents: Location and usage information for an EV charger session at an NYC municipal lot or garage.
Date Coverage
Earliest Date: Not stated on the About page. Query the date column in the dataset to determine the minimum date.
Latest Date: Not stated on the About page. Query the date column in the dataset to determine the maximum date.
Note: The page reports that the dataset was last updated on September 9, 2026. This is the dataset update date, not necessarily the latest transaction date.
Important Columns
1. Date (date): Date of the charging transaction.
2. Station Name (station_name): Unique identifier assigned to the EV charger.
3. Location Name (location_name): Name of the municipal parking lot or garage where the charger is installed.
4. Charge Duration (min) (charge_duration_min): Number of minutes the charger was in use.
5. Energy Provided (kWh) (energy_provided_kwh): Amount of energy delivered during the charging session, measured in kilowatt-hours.
Other useful fields include connected_time, disconnected_time, connected_duration_min, session_status, and invalidity_reason.
Location Information
Does the dataset contain latitude and longitude? No latitude or longitude fields are listed among the 15 columns in the dataset's published schema.
Does it contain location names? Yes. The location_name field identifies the municipal lot or garage. The country field is also provided.
Data Quality Observations
Missing Values: Not assessed from the About page. Inspect null/blank values in each column before analysis.
Duplicate Records: Not assessed from the About page. Check for duplicate charging-session records using suitable identifiers and combinations of fields; do not assume repeated station names are duplicates because a station can have multiple sessions.
Unusual Values: Not assessed from the About page. Validate negative or implausible durations/energy values, inconsistent connected and disconnected times, and records marked invalid. The session_status and invalidity_reason fields can help identify invalid sessions.
Initial Findings
1. The dataset contains approximately 259K records and 15 columns, and is updated daily. It can support analysis of EV charger usage at NYC municipal lots and garages.
2. The date, location_name, charge_duration_min, and energy_provided_kwh fields can be used to study charging activity, compare locations, and summarize energy consumption and session duration.
3. The published schema does not list geographic coordinates. Location-level analysis is possible using location_name, but mapping precise charger locations would require an additional geospatial source or verified coordinates.