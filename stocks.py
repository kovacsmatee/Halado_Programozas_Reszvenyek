import requests    #HTTP-kérések küldése az Alpha Vantage API felé és a JSON-válasz letöltése.
import pandas as pd   #az idősoros tőzsdei adatok tárolása, rendezése, átalakítása DataFrame formában.
import mplfinance as mpf   #speciális grafikonrajzoló könyvtár tőzsdei (OHLC/gyertya) ábrákhoz, volume panellel és mozgóátlagokkal.
from datetime import datetime  #az API-tól kapott időbélyegek ("YYYY-MM-DD HH:MM:SS") átalakítása Python datetime objektumokká.
import tkinter as tk   #a grafikus felület megvalósítása
from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg   #mplfinance által létrehozott ábrák beágyazása Tkinter-ablakba.

API_KEY = '5A4VJULQO65FL9T0'  #API kulcs, Alpha Vantage API

def get_data(symbol: str) -> pd.DataFrame:  #az adatlekérő és feldolgozó függvény, bemenet egy részvényszimbólum (pl. “META”).
   
    url = 'https://www.alphavantage.co/query'   #Alpha Vantage intraday adat lekérése és DataFrammé alakítása.
    params = {
        'function': 'TIME_SERIES_INTRADAY',       #TIME_SERIES_INTRADAY, 1 perces (interval=1min)
        'symbol': symbol,
        'apikey': API_KEY,
        'datatype': 'json',
        'interval': '1min',
        'outputsize': 'compact',
    }

    resp = requests.get(url, params=params)        #requests.get() hívással elküldi a kérést, JSON-ként beolvassa a választ.
    data = resp.json()

    if resp.status_code != 200:
        raise Exception("HTTP request hiba")        #ha nem 200‑as a státuszkód, “HTTP request hiba”;

    key = 'Time Series (1min)'
    if key not in data:
        raise ValueError(f"API hiba vagy limit. {data}")

    ts = data[key]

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
        print(v, end='\n\n')

    df = pd.DataFrame(rows)
    df = df.sort_values('Date')
    df.set_index('Date', inplace=True)

    #utolsó 60 gyertya
    df = df.tail(60)
    return df

def show_chart():
    symbol = entry_symbol.get().strip().upper()
    if not symbol:
        messagebox.showwarning("Hiba, Kérlek add meg a részvény szimbólumát (pl. META, TSLA).")
        return

    try:
        df = get_data(symbol)
    except Exception as e:
        messagebox.showerror("Hiba", f"Nem sikerült lekérni az adatokat:\n{e}")
        return

    #új ablak a grafikonhoz
    chart_win = tk.Toplevel(root)
    chart_win.title(f"{symbol} perces árfolyam")

    #mplfinance ábra létrehozása objektumként
    fig, _ = mpf.plot(
        df,
        type='candle',
        style='yahoo',
        title=f'{symbol} perces árfolyam',
        ylabel='Ár (USD)',
        volume=True,
        mav=(5, 20),
        figsize=(10, 6),
        returnfig=True  
    )

    canvas = FigureCanvasTkAgg(fig, master=chart_win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

if __name__ == "__main__":
    try:
        #GUI felület
        root = tk.Tk()
        root.title("Részvény árfolyam grafikon")
        root.geometry("400x150")

        frame = ttk.Frame(root, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        label = ttk.Label(frame, text="Részvény szimbólum (pl. META, TSLA, AAPL):")
        label.pack(anchor="w")

        entry_symbol = ttk.Entry(frame)
        entry_symbol.pack(fill=tk.X, pady=5)
        entry_symbol.insert(0, "META")  #alapértelmezett példa

        btn = ttk.Button(frame, text="Grafikon rajzolása", command=show_chart)
        btn.pack(pady=10)

        root.mainloop()
    except KeyboardInterrupt:
        print("Bezárás...")
    except:
        print("Hiba tötént..")