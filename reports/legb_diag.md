# Leg B data diagnostics

```
{
 "tables": [
  {
   "Tables_in_options": "option_chain"
  },
  {
   "Tables_in_options": "volatility_history"
  }
 ],
 "columns": [
  {
   "Field": "date",
   "Type": "date",
   "Null": "NO",
   "Key": "PRI",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "act_symbol",
   "Type": "varchar(64)",
   "Null": "NO",
   "Key": "PRI",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "expiration",
   "Type": "date",
   "Null": "NO",
   "Key": "PRI",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "strike",
   "Type": "decimal(7,2)",
   "Null": "NO",
   "Key": "PRI",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "call_put",
   "Type": "varchar(64)",
   "Null": "NO",
   "Key": "PRI",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "bid",
   "Type": "decimal(7,2)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "ask",
   "Type": "decimal(7,2)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "vol",
   "Type": "decimal(5,4)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "delta",
   "Type": "decimal(5,4)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "gamma",
   "Type": "decimal(5,4)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "theta",
   "Type": "decimal(5,4)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "vega",
   "Type": "decimal(5,4)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  },
  {
   "Field": "rho",
   "Type": "decimal(5,4)",
   "Null": "YES",
   "Key": "",
   "Default": null,
   "Extra": ""
  }
 ],
 "symbol_range": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20MIN%28%60date%60%29%20AS%20min_date%2C%20MAX%28%60date%60%29%20AS%20max_date%2C%20COUNT%28%2A%29%20AS%20n%20FROM%20option_chain%20WHERE%20act_symbol%20%3D%20%27QQQ%27: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=45)",
 "call_put_values": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20DISTINCT%20call_put%20FROM%20option_chain%20WHERE%20act_symbol%20%3D%20%27QQQ%27%20LIMIT%205: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=45)",
 "sample_expirations": [],
 "sample_rows": [],
 "nearby_dates": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20DISTINCT%20%60date%60%20FROM%20option_chain%20WHERE%20act_symbol%20%3D%20%27QQQ%27%20AND%20%60date%60%20BETWEEN%20%272020-11-16%27%20AND%20%272020-11-30%27%20LIMIT%2020: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=45)"
}
```
