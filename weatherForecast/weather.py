from PIL import Image, ImageTk
import os
import requests
import tkinter as tk
from tkinter import messagebox, scrolledtext
from datetime import datetime
from tkinter import ttk
import tkinter.font as tkfont

_BANNER_BG = "#2b7a78"
_BANNER_FG = "#ffffff"
_BANNER_SUB_FG = "#d9f0ee"
_BTN_BG = "#3aa7a3"
_BTN_FG = "#ffffff"
_BTN_ACTIVE = "#2a8f8b"
_ENTRY_BG = "#ffffff"
_ENTRY_FG = "#222222"
_SEPARATOR = "#d8e6e5"

_original_tk = tk.Tk


def _tk_wrapper(*args, **kwargs):
    root = _original_tk(*args, **kwargs)

    try:
        root.geometry("760x520")
        root.minsize(640, 420)
        root.configure(bg=_BG)
    except Exception:
        pass

    
    try:
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=10)
        header_font = tkfont.Font(root=root, family=default_font.cget("family"), size=16, weight="bold")
        subtitle_font = tkfont.Font(root=root, family=default_font.cget("family"), size=9)
    except Exception:
        header_font = ("TkDefaultFont", 16, "bold")
        subtitle_font = ("TkDefaultFont", 9)

   
    root.option_add("*Font", default_font)
    root.option_add("*Foreground", "#222222")
    root.option_add("*Background", _BG)
    root.option_add("*Button.Background", _BTN_BG)
    root.option_add("*Button.Foreground", _BTN_FG)
    root.option_add("*Button.ActiveBackground", _BTN_ACTIVE)
    root.option_add("*Entry.Background", _ENTRY_BG)
    root.option_add("*Entry.Foreground", _ENTRY_FG)
    root.option_add("*Text.Background", "#ffffff")
    root.option_add("*Text.Foreground", "#222222")

    
    try:
        banner = tk.Frame(root, bg=_BANNER_BG, height=64)
        banner.pack(fill=tk.X, side=tk.TOP)
        title = tk.Label(banner, text="Weather Forecast", bg=_BANNER_BG, fg=_BANNER_FG, font=header_font)
        title.pack(side=tk.LEFT, padx=14, pady=10)
        subtitle = tk.Label(banner, text="Fast • Simple • Beautiful", bg=_BANNER_BG, fg=_BANNER_SUB_FG, font=subtitle_font)
        subtitle.pack(side=tk.LEFT, padx=6, pady=12)
        
        accent = tk.Label(banner, text="☀️", bg=_BANNER_BG, fg=_BANNER_FG, font=header_font)
        accent.pack(side=tk.RIGHT, padx=12)
        sep = tk.Frame(root, height=2, bg=_SEPARATOR)
        sep.pack(fill=tk.X)
    except Exception:
        pass

   
    try:

        style = ttk.Style(root)
        
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "TButton",
            background=_BTN_BG,
            foreground=_BTN_FG,
            padding=6,
            relief="flat",
            focusthickness=3,
        )
        style.map("TButton", background=[("active", _BTN_ACTIVE)])
        style.configure("TLabel", background=_BG, foreground="#222222")
        style.configure("TEntry", fieldbackground=_ENTRY_BG, foreground=_ENTRY_FG)
    except Exception:
        pass

    return root


tk.Tk = _tk_wrapper



API_KEY = os.getenv("OPENWEATHER_API_KEY", "your_api_key_here") 

BASE_WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
BASE_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
UNITS = "metric"  

def fetch_current_weather(city):
    if not API_KEY:
        raise RuntimeError("API key not set. Set OPENWEATHER_API_KEY env var or edit API_KEY in the script.")
    params = {"q": city, "appid": API_KEY, "units": UNITS}
    resp = requests.get(BASE_WEATHER_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()

def fetch_forecast(city):
    if not API_KEY:
        raise RuntimeError("API key not set. Set OPENWEATHER_API_KEY env var or edit API_KEY in the script.")
    params = {"q": city, "appid": API_KEY, "units": UNITS}
    resp = requests.get(BASE_FORECAST_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()

def format_current(data):
    name = data.get("name", "Unknown location")
    sys = data.get("sys", {})
    country = sys.get("country", "")
    weather = data["weather"][0]
    main = data.get("main", {})
    wind = data.get("wind", {})
    dt = datetime.fromtimestamp(data.get("dt", 0)).strftime("%Y-%m-%d %H:%M")
    lines = [
        f"Current weather for: {name}, {country}",
        f"Time: {dt}",
        f"Condition: {weather.get('main', '')} - {weather.get('description', '')}",
        f"Temperature: {main.get('temp', 'N/A')} °{ 'C' if UNITS=='metric' else 'F' }",
        f"Feels like: {main.get('feels_like', 'N/A')}",
        f"Humidity: {main.get('humidity', 'N/A')}%",
        f"Pressure: {main.get('pressure', 'N/A')} hPa",
        f"Wind: {wind.get('speed', 'N/A')} m/s",
    ]
    return "\n".join(lines)

def format_forecast(data, items=5):

    lines = ["\nForecast (next intervals):"]
    lst = data.get("list", [])[:items]
    for entry in lst:
        dt_txt = entry.get("dt_txt", "")
        weather = entry["weather"][0]
        main = entry.get("main", {})
        lines.append(f"{dt_txt} | {weather.get('main','')} - {weather.get('description','')} | Temp: {main.get('temp','N/A')}°")
    return "\n".join(lines)

def get_weather_action():
    city = city_var.get().strip()
    if not city:
        messagebox.showinfo("Input required", "Please enter a city name.")
        return
    output.delete("1.0", tk.END)
    try:
        output.insert(tk.END, "Fetching current weather...\n")
        current = fetch_current_weather(city)
        output.delete("1.0", tk.END)
        output.insert(tk.END, format_current(current))
    except requests.HTTPError as e:
        try:
            msg = e.response.json().get("message", e.response.text)
        except Exception:
            msg = str(e)
        output.delete("1.0", tk.END)
        output.insert(tk.END, f"Error fetching current weather: {msg}")
        return
    except Exception as e:
        output.delete("1.0", tk.END)
        output.insert(tk.END, f"Error: {e}")
        return


    try:
        output.insert(tk.END, "\n\nFetching forecast...\n")
        forecast = fetch_forecast(city)
        output.insert(tk.END, format_forecast(forecast, items=8))
    except requests.HTTPError as e:
        try:
            msg = e.response.json().get("message", e.response.text)
        except Exception:
            msg = str(e)
        output.insert(tk.END, f"\n\nError fetching forecast: {msg}")
    except Exception as e:
        output.insert(tk.END, f"\n\nError fetching forecast: {e}")


root = tk.Tk()
root.title("Weather Forecast")

frm = tk.Frame(root, padx=10, pady=10)
frm.pack(fill=tk.BOTH, expand=True)

tk.Label(frm, text="City:").grid(row=0, column=0, sticky="w")
city_var = tk.StringVar(value="Delhi")
city_entry = tk.Entry(frm, textvariable=city_var, width=30)
city_entry.grid(row=0, column=1, padx=(5, 10))

get_btn = tk.Button(frm, text="Get Weather", command=get_weather_action)
get_btn.grid(row=0, column=2)

output = scrolledtext.ScrolledText(frm, width=70, height=20)
output.grid(row=1, column=0, columnspan=3, pady=(10,0))

root.bind("<Return>", lambda event: get_weather_action())

if not API_KEY:
    output.insert(tk.END, "API key not set. Set OPENWEATHER_API_KEY env var or edit API_KEY in this script.\n")


root.mainloop()
