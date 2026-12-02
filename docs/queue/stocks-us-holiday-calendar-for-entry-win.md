# Stocks Us Holiday Calendar For Entry Win

<!-- drafted by the CIOS dev queue (job #1110, model tier mid); merged on green CI, reported -->
## Stocks: US Holiday Calendar for Entry Window

To ensure compliance with US market regulations and maintain liquidity during trading hours, the `entry_window_open` function must adhere to the following US market holidays:

- New Year's Day
- Martin Luther King Jr. Day
- Presidents' Day
- Good Friday
- Memorial Day
- Independence Day
- Labor Day
- Columbus Day
- Veterans Day
- Thanksgiving Day
- Christmas Day

For the year 2026, the static holiday table is as follows:

| Date       | Holiday                |
|------------|------------------------|
| Jan 1      | New Year's Day           |
| Jan 18     | Martin Luther King Jr. Day |
| Feb 20     | Presidents' Day          |
| Apr 14     | Good Friday              |
| May 29     | Memorial Day             |
| Jul 4      | Independence Day         |
| Sep 4      | Labor Day                |
| Oct 11     | Columbus Day             |
| Nov 11     | Veterans Day             |
| Nov 22     | Thanksgiving Day         |
| Dec 25     | Christmas Day            |

Please note that the holiday table will be refreshed annually on December 1st of each year. This ensures that the system remains up-to-date with any changes in the US market calendar.

To verify the functionality of the `entry_window_open` function, automated tests should be conducted to confirm that the entry window does not open on holidays and opens as expected on regular weekdays. These tests should cover both paper trading scenarios and actual market conditions.
