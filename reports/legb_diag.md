# Leg B data diagnostics

```
{
 "tables": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SHOW%20TABLES: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "min_date": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20MIN%28%60date%60%29%20AS%20min_date%20FROM%20option_chain: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "max_date": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20MAX%28%60date%60%29%20AS%20max_date%20FROM%20option_chain: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "symbols_on_sample_date": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20DISTINCT%20act_symbol%20FROM%20option_chain%20WHERE%20%60date%60%20%3D%20%272022-12-19%27%20LIMIT%2060: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "etfs_on_sample_date": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20act_symbol%2C%20COUNT%28%2A%29%20AS%20n%20FROM%20option_chain%20WHERE%20%60date%60%20%3D%20%272022-12-19%27%20AND%20act_symbol%20IN%20%28%27QQQ%27%2C%27SPY%27%2C%27IWM%27%2C%27DIA%27%2C%27TQQQ%27%2C%27NDX%27%2C%27XND%27%29%20GROUP%20BY%20act_symbol: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "sample_rows_any_symbol": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20%2A%20FROM%20option_chain%20WHERE%20%60date%60%20%3D%20%272022-12-19%27%20LIMIT%205: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "nearby_dates_any_symbol": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20DISTINCT%20%60date%60%20FROM%20option_chain%20WHERE%20%60date%60%20BETWEEN%20%272022-12-12%27%20AND%20%272022-12-26%27%20LIMIT%2020: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)"
}
```
