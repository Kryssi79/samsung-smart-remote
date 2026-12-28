import tkinter as tk

root = tk.Tk()
root.title("Emoji-Test")

# Rendert ein mehrfarbiges Emoji direkt als UTF-8-Text
label1 = tk.Label(root, text="🚀 Ubuntu 26.04 & Tkinter 🐧", font=("Sans", 24))
label1.pack(padx=20, pady=20)

label2 = tk.Label(root, text="UTF ICO Test: 🚀 💾 🔍 🥰 😁 😁 ➕ ➖ ⚙️ 🏠 ⚠️ ⚒ ", font=("Sans", 22))
label2.pack(padx=20, pady=40)

# Erzwingt für dieses Label die Farb-Emoji-Schriftart
label2 = tk.Label(
    root, 
    text="UTF Code: \U0001F4C1 \u2699 \u26a0  als ico: ⚙️ 🏠 ⚠️ ⚒ ", 
    font=("Noto Color Emoji", 22)
)
label2.pack(padx=20, pady=50)

label3 = tk.Label(
    root, 
    text="UTF: \U0001F4C1 \u2699 💾 🔍 ⚙️ 🏠 ⚠️ ⚒ 🎬 📺 🌐 ", 
    font=("Blobmoji", 22)
)
label3.pack(padx=20, pady=60)

# --- NEUER BEREICH: Buttons mit Icons ---
button_frame = tk.Frame(root)
button_frame.pack(pady=20)

btn_speichern = tk.Button(
    button_frame, 
    text="💾 Test Text 🥰🚀 \r\n Zeile 2: 🔍 ⚙️ 🏠 ⚠️ ⚒ 🎬 📺 🌐 ", 
    font=("Blobmoji", 16), 
    padx=15, 
    pady=7,
    bg='#d0d0ff', 
    command=lambda: aktion_ausfuehren("ButtonTest")
)
btn_speichern.pack(side=tk.LEFT, padx=10)

root.mainloop()
