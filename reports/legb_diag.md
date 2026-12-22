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
 "min_date": [
  {
   "min_date": "2019-02-09"
  }
 ],
 "max_date": [
  {
   "max_date": "2026-12-21"
  }
 ],
 "symbols_on_sample_date": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20DISTINCT%20act_symbol%20FROM%20option_chain%20WHERE%20%60date%60%20%3D%20%272022-12-19%27%20LIMIT%2060: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "etfs_on_sample_date": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20act_symbol%2C%20COUNT%28%2A%29%20AS%20n%20FROM%20option_chain%20WHERE%20%60date%60%20%3D%20%272022-12-19%27%20AND%20act_symbol%20IN%20%28%27QQQ%27%2C%27SPY%27%2C%27IWM%27%2C%27DIA%27%2C%27TQQQ%27%2C%27NDX%27%2C%27XND%27%29%20GROUP%20BY%20act_symbol: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)",
 "sample_rows_any_symbol": [
  {
   "date": "2022-12-19",
   "act_symbol": "A",
   "expiration": "2023-01-20",
   "strike": "105.00",
   "call_put": "Call",
   "bid": "40.00",
   "ask": "43.40",
   "vol": "0.2980",
   "delta": "0.9999",
   "gamma": "0.0000",
   "theta": "-0.0126",
   "vega": "0.0001",
   "rho": "0.0917"
  },
  {
   "date": "2022-12-19",
   "act_symbol": "A",
   "expiration": "2023-01-20",
   "strike": "105.00",
   "call_put": "Put",
   "bid": "0.05",
   "ask": "0.25",
   "vol": "0.3725",
   "delta": "-0.0009",
   "gamma": "0.0002",
   "theta": "-0.0008",
   "vega": "0.0013",
   "rho": "-0.0001"
  },
  {
   "date": "2022-12-19",
   "act_symbol": "A",
   "expiration": "2023-01-20",
   "strike": "110.00",
   "call_put": "Call",
   "bid": "35.00",
   "ask": "38.50",
   "vol": "0.2980",
   "delta": "0.9996",
   "gamma": "0.0001",
   "theta": "-0.0134",
   "vega": "0.0006",
   "rho": "0.0960"
  },
  {
   "date": "2022-12-19",
   "act_symbol": "A",
   "expiration": "2023-01-20",
   "strike": "110.00",
   "call_put": "Put",
   "bid": "0.05",
   "ask": "0.15",
   "vol": "0.3725",
   "delta": "-0.0034",
   "gamma": "0.0006",
   "theta": "-0.0026",
   "vega": "0.0045",
   "rho": "-0.0005"
  },
  {
   "date": "2022-12-19",
   "act_symbol": "A",
   "expiration": "2023-01-20",
   "strike": "115.00",
   "call_put": "Call",
   "bid": "30.00",
   "ask": "33.30",
   "vol": "0.2980",
   "delta": "0.9978",
   "gamma": "0.0005",
   "theta": "-0.0151",
   "vega": "0.0030",
   "rho": "0.1001"
  }
 ],
 "nearby_dates_any_symbol": "error: GET failed: https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master?q=SELECT%20DISTINCT%20%60date%60%20FROM%20option_chain%20WHERE%20%60date%60%20BETWEEN%20%272022-12-12%27%20AND%20%272022-12-26%27%20LIMIT%2020: HTTPSConnectionPool(host='www.dolthub.com', port=443): Read timed out. (read timeout=40)"
}
```
