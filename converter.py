import tkinter as tk

class Converter:
    def __init__(self, master):
        self.master = master
        self.master.title("Inch to Fraction to MM Converter")
        self.master.geometry("350x300")  # Set smaller, more compact size
        # Simplified layout
        self.frame = tk.Frame(self.master)
        self.frame.pack(padx=10, pady=10)
        
        self.inch_label = tk.Label(self.frame, text="Inches:")
        self.inch_label.grid(row=0, column=0)
        self.inch_entry = tk.Entry(self.frame)
        self.inch_entry.grid(row=0, column=1)
        
        self.convert_button = tk.Button(self.frame, text="Convert", command=self.convert)
        self.convert_button.grid(row=1, columnspan=2)
        
        self.result_label = tk.Label(self.frame, text="Result:")
        self.result_label.grid(row=2, column=0)
        self.result = tk.Label(self.frame, text="")
        self.result.grid(row=2, column=1)
        
    def convert(self):
        inches = float(self.inch_entry.get())
        mm = inches * 25.4
        self.result.config(text=f"{mm:.2f} mm")

if __name__ == '__main__':
    root = tk.Tk()
    app = Converter(root)
    root.mainloop()