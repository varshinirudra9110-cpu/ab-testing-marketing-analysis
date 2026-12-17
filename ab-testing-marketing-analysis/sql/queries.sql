-- 1. Conversion rate by test group
SELECT test_group, COUNT(*) AS users, SUM(converted) AS conversions,
       ROUND(100.0*SUM(converted)/COUNT(*),2) AS conversion_rate_pct
FROM ab_data GROUP BY test_group;

-- 2. Conversion rate by day of week
SELECT most_ads_day, test_group, ROUND(100.0*SUM(converted)/COUNT(*),2) AS conversion_rate_pct
FROM ab_data GROUP BY most_ads_day, test_group;

-- 3. Conversion rate by hour of day
SELECT most_ads_hour, test_group, ROUND(100.0*SUM(converted)/COUNT(*),2) AS conversion_rate_pct
FROM ab_data GROUP BY most_ads_hour, test_group;
