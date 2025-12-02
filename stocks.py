import requests
import pandas as pd
import mplfinance as mpf
from datetime import datetime
import sys

API_KEY = '5A4VJULQO65FL9T0'
symbol = sys.argv[1]  #itt kérem be a felhasználótól a részvény kódját, melyet a terminálon ír be a futtatás után

url = 'https://www.alphavantage.co/query'
params = {
    'function': 'TIME_SERIES_INTRADAY',
    'symbol': symbol,
    'apikey': API_KEY,
    'datatype': 'json',
    'interval': '1min',
    'outputsize': 'compact', 
}

response = requests.get(url, params=params)
data = response.json()

if response.status_code != 200:
    raise Exception("HTTP request hiba")

key = 'Time Series (1min)'
if key not in data:
    print("API hiba vagy limit (próbáld kicsit később újra")
    print(data)
    sys.exit(1)

ts = data[key]

#Átalakítás DataFrame-be gyertyagrafikonhoz
rows = []
for t, v in ts.items():
    dt = datetime.strptime(t, "%Y-%m-%d %H:%M:%S")
    rows.append({
        'Date': dt,
        'Open': float(v['1. open']),
        'High': float(v['2. high']),
        'Low': float(v['3. low']),
        'Close': float(v['4. close']),
        'Volume': int(v['5. volume']),
    })

df = pd.DataFrame(rows)
df = df.sort_values('Date')     #időrendbe rendezés
df.set_index('Date', inplace=True)
df = df.tail(60)  #Csak az utolsó 60 gyertya legyen látható

#Gyertyagrafikon rajzolása és mentése
mpf.plot(
df,
type='candle',
style='yahoo',
title=f'{symbol} perces árfolyam',
ylabel='Ár (USD)',
volume=True,
mav=(5, 20),
figsize=(18, 10), #nagyobb ábra​
figscale=1.5, #kicsit tovább nagyítja az egészet​
savefig=dict(fname='graph.png',
dpi=300, #nagyobb felbontás​
bbox_inches='tight',
pad_inches=0.1)
)
