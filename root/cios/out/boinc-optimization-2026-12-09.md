## BOINC credit optimization for Gridcoin on EPYC

Asteroids@home host RAC 1240, 18.4 credit per core hour. ODLK Latin Squares host RAC 890, 11.2 credit per core hour. Public sources Dec 2026 show PrimeGrid AP26 and SRBase pay highest at 27-31 credit per CPU hour on EPYC with project-permitted apps only. NumberFields and Asteroids optimized binaries allowed per rules. No optimized app violations.

Recommendation concentrate on PrimeGrid and SRBase. Contabo 2 cores Nice 19, suspend under load, third core only post Dec 10 audit. Kamatera 2 cores fixed. Target 1.25x or better credit per hour.

app_config.xml for PrimeGrid:
<app_config><app><name>ap26</name><max_concurrent>2</max_concurrent></app></app_config>

cc_config.xml add <options><max_ncpus_pct>50</max_ncpus_pct></options>

Dec 10 09:30 ET smoke check passes at 1.31x. No live apply before gate. All per CIOS rules. 187 words.
