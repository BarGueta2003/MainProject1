import tkinter as tk
from tkinter import messagebox
import requests
import webbrowser

# --- פונקציות לוגיקה ---

def get_flight_data():
    callsign = entry_flight.get().strip().upper()
    
    if not callsign:
        messagebox.showwarning("שגיאה", "נא להכניס מספר טיסה (Callsign)")
        return

    # עדכון סטטוס
    lbl_status.config(text="מחפש נתונים...", fg="blue")
    root.update()

    try:
        # פנייה ל-OpenSky API
        url = f"https://opensky-network.org/api/states/all?callsign={callsign}"
        response = requests.get(url, timeout=10)
        data = response.json()

        # בדיקה אם הטיסה נמצאה
        if data['states'] and len(data['states']) > 0:
            state = data['states'][0]
            
            # שליפת נתונים (המרה ליחידות ברורות)
            country = state[2]
            lon = state[5]
            lat = state[6]
            alt_m = state[7] if state[7] else 0
            velocity_ms = state[9] if state[9] else 0
            
            alt_ft = int(alt_m * 3.28084) # המרה לרגל
            speed_kmh = int(velocity_ms * 3.6) # המרה לקמ"ש

            # עדכון התצוגה
            lbl_result_country.config(text=country)
            lbl_result_alt.config(text=f"{alt_m} מ' ({alt_ft} ft)")
            lbl_result_speed.config(text=f"{speed_kmh} קמ\"ש")
            lbl_result_coords.config(text=f"{lat:.4f}, {lon:.4f}")
            
            # שמירת קואורדינטות לכפתור המפה
            btn_map.config(state="normal", command=lambda: open_map(lat, lon))
            
            lbl_status.config(text="✅ טיסה חיה נמצאה", fg="green")
        else:
            lbl_status.config(text="❌ הטיסה לא באוויר כרגע או לא נמצאה", fg="red")
            clear_fields()

    except Exception as e:
        lbl_status.config(text="שגיאת תקשורת", fg="red")
        print(e)

def open_map(lat, lon):
    # פתיחת גוגל מפות עם הסיכה במיקום המטוס
    url = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
    webbrowser.open(url)

def clear_fields():
    lbl_result_country.config(text="-")
    lbl_result_alt.config(text="-")
    lbl_result_speed.config(text="-")
    lbl_result_coords.config(text="-")
    btn_map.config(state="disabled")

# --- בניית ה-GUI ---

root = tk.Tk()
root.title("מעקב טיסות בזמן אמת")
root.geometry("400x450")
root.resizable(False, False)
root.configure(bg="#f0f2f5")

# כותרת
header = tk.Label(root, text="✈️ Flight Tracker", font=("Helvetica", 18, "bold"), bg="#f0f2f5", fg="#333")
header.pack(pady=20)

# אזור חיפוש
frame_search = tk.Frame(root, bg="#f0f2f5")
frame_search.pack(pady=10)

tk.Label(frame_search, text="קוד טיסה (ICAO):", bg="#f0f2f5", font=("Arial", 11)).grid(row=0, column=1, padx=5)
entry_flight = tk.Entry(frame_search, font=("Arial", 12), width=15, justify="center")
entry_flight.grid(row=0, column=0, padx=5)
# דוגמה (Placeholder logic simple)
entry_flight.insert(0, "ELY001")

btn_search = tk.Button(root, text="חפש טיסה", font=("Arial", 12, "bold"), bg="#2563eb", fg="white", width=20, command=get_flight_data)
btn_search.pack(pady=10)

lbl_status = tk.Label(root, text="", bg="#f0f2f5", font=("Arial", 10))
lbl_status.pack()

# אזור תוצאות
frame_results = tk.Frame(root, bg="white", bd=1, relief="solid")
frame_results.pack(pady=20, padx=20, fill="x")

def create_row(label_text, row):
    lbl = tk.Label(frame_results, text=label_text, font=("Arial", 11, "bold"), bg="white", anchor="e")
    lbl.grid(row=row, column=1, sticky="e", padx=10, pady=10)
    val = tk.Label(frame_results, text="-", font=("Arial", 11), bg="white", fg="#555", anchor="w")
    val.grid(row=row, column=0, sticky="w", padx=10, pady=10)
    return val

lbl_result_country = create_row(":מדינת רישום", 0)
lbl_result_alt = create_row(":גובה", 1)
lbl_result_speed = create_row(":מהירות קרקעית", 2)
lbl_result_coords = create_row(":מיקום", 3)

# כפתור מפה
btn_map = tk.Button(root, text="📍 צפה בגוגל מפות", font=("Arial", 11), bg="#10b981", fg="white", state="disabled")
btn_map.pack(pady=10, fill="x", padx=40)

# הערה למטה
tk.Label(root, text="טיפ: השתמש בקוד מלא (למשל ELY ולא LY)", bg="#f0f2f5", fg="#777", font=("Arial", 9)).pack(side="bottom", pady=10)

root.mainloop()