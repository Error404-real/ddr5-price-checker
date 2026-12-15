"""
I love ddr5 ram i love coding i love vscode i love python
TODO 
\1. hi lol
\2. def price_lookup(self) <---- it will return a price from all_ram_price that suits the inputted Speed,CL,Size done
\3. use tkinter to make a gui window
"""

#Backend
from bs4 import BeautifulSoup
import re
import sys
import requests
import json


class Ram:
    def __init__(self,speed=6000,CL=30,size=32,price=4680,time="1-12-2026"):
        
        speed_match = re.search(r"^([1-9]\d{3,4})\s*(?:MT/s)?(?:MTS)?$", str(speed), re.IGNORECASE)
        if speed_match == None:
            raise ValueError("Speed input is invalid")
        speed = int(speed_match.group(1))
        cl_match = re.search(r"^(?:CL)?\s*(\d{2})$", str(CL), re.IGNORECASE)
        if cl_match == None:
            raise ValueError("CL input is invalid")
        CL = int(cl_match.group(1))
        size_match = re.search(r"^(\d{1,3})\s*(?:gb)?g?$", str(size), re.IGNORECASE)
        if not size_match:
            raise ValueError("Size input is invalid")
        size = int(size_match.group(1))
        
        self.speed = speed
        self.CL = CL
        self.size = size
        self.price = price 
        self.time = time

    def __str__(self):
        return f"The price for a {self.size}GB {self.speed}MT/s CL{self.CL} ram kit is ${self.price} as of {self.time}"
    
    def all_ram_prices(self):
        #Note:
        #For this function, the original intended work is to retrieve live data from price.com.hk
        #But due to certain circumstances, the function was implemented insuccessfully
        #In the code below, in the try block and below, all code will be ran without being able to extract usable data
        #Causing the list "hits" be empty, so all returned value will be from the backup file "ddr5_ram_prices_hk_new-vs.json"(from 4-12-2026)
        #All code are not removed to show the intended implementation

        with open("ddr5_ram_prices_hk_new-v2.json","r", encoding="utf-8") as file:
            backup = json.load(file)
        User_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"
        timeout_value = 10
        url = "https://www.price.com.hk/category.php?c=100027"
        try:
            response = requests.get(url, headers={"User-Agent":User_agent},timeout=timeout_value)
            response.raise_for_status()
            text = response.text
            hits = []
            hitted = set()
            for match in re.finditer(r'"product"\s*:\s*\{}', text):
                start = match.start()
                area = text[start: start + 4500]
                    
                name_match = re.search(r'"name"\s*:\s*"([^"]+)"', area)
                if not name_match:
                    continue
                raw_name = name_match.group(1)
                try:    
                    raw_name = json.loads(f'"{raw_name}"')
                except json.JSONDecodeError:
                    pass
                clean_name = " ".join(raw_name.split()).strip()

                if "ddr5" not in clean_name.lower() or clean_name in hitted:
                    continue

                price_find = " ".join(re.findall(
                    r'"(?:displaySellingPrice|formattedDisplaySellingPrice|displayOriginalPrice)"\s*:\s*(".*?"|\d+(?:\.\d+)?)',
                    area,
                    re.IGNORECASE
                    )
                )
                price_result = re.findall(r"(?:HK\$|\$)?\s*(\d{1,3}(?:,\d{3})*|\d+)(?:\.\d{1,2})?",
                    price_find,
                    re.IGNORECASE,
                )
                num_prices = [int(p.replace(",", "")) for p in price_result]
                clean_price = (round(sum(num_prices)/len(num_prices))
                               if num_prices
                               else None
                               )
                if clean_name and clean_price is not None and clean_name not in hitted:
                    hitted.add(clean_name)
                    hits.append({"name" : clean_name, "price_avg": clean_price})
            
            return hits if hits else backup
        except requests.RequestException:
            return backup

    def price_lookup(self):
        listings = self.all_ram_prices()
        if not listings:
            print("no listings found")
            return None
        speed1 = str(self.speed)
        cl1 = str(self.CL)
        size1 = str(self.size)

        speed_pat = re.compile(rf"(?<!\d){re.escape(speed1)}(?!\d)",re.IGNORECASE)
        cl_pat = re.compile(rf"C(?:L)?{re.escape(cl1)}", re.IGNORECASE)
        size_pat = re.compile(rf"(?<![xX*\d]){re.escape(size1)}\s*GB(?![A-Za-z0-9_])", re.IGNORECASE)
        valid = []

        for item in listings:
            title = str(item.get("name"))
            price = item.get("price_avg")
            if price == None:
                continue
            if (speed_pat.search(title) and
                cl_pat.search(title) and
                size_pat.search(title)
                ):
                valid.append(item)
        if not valid: 
            return (f"No valid DDR5 listings found")
        prices = [i["price_avg"] for i in valid]
        for j in valid:
            f"{j['name']} ${j['price_avg']}"
        end = f"{len(valid)} listings found.\n Cheapest price is {min(prices)}.\n Most expensive price is {max(prices)}\n{'\n'.join(f'{j["name"]} ${j["price_avg"]}' for j in valid)}"
        return end

#GUI
import tkinter as tk
from tkinter import ttk
sp = cl = size = 0
def gui():

    def call():
        sp_ = str(speed_gui.get()) 
        cl_ = str(cl_gui.get())
        size_ = str(size_gui.get())
        try:
            ram1 = Ram(sp_,cl_,size_)
        except ValueError:
            clear()
            summary.set("Invalid inputs")
            return
        results = ram1.price_lookup()
        summary.set(results)

    def clear():
        speed_gui.set("")
        cl_gui.set("")
        size_gui.set("")
        summary.set("")

    root = tk.Tk()
    speed_gui = tk.StringVar()
    cl_gui = tk.StringVar()
    size_gui = tk.StringVar()
    summary = tk.StringVar()

    root.geometry("475x500")
    root.configure(bg="#121212")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0,weight=1)

    frm = tk.Frame(root,padx=10,pady=10,bg="#121212")
    frm.columnconfigure(0,weight=1,uniform="column")
    frm.columnconfigure(1,weight=1,uniform="column")
    frm.columnconfigure(2,weight=1,uniform="column")
    frm.grid(sticky="nsew")
    
    tk.Label(frm,text="DDR5 Ram Price Lookup",bg="#121212",fg="#E5E7EB",font=("Segoe UI", 15, "bold")).grid(column=0,row=0,sticky="ew",columnspan=3,padx=3,pady=3)
    tk.Label(frm,text="Speed('XXXX MT/s')",bg="#121212",fg="#E5E7EB",font=("Segoe UI", 10)).grid(column=0,row=1,sticky="ew")
    tk.Entry(frm,textvariable=speed_gui,bg="#3B82F6",fg="#FFFFFF",font=("Segoe UI", 11)).grid(column=0,row=2,sticky="ew",padx=4) 
    tk.Label(frm,text="CL (CAS Latency) ('CLXX')",bg="#121212",fg="#E5E7EB",font=("Segoe UI", 10)).grid(column=1,row=1,sticky="ew")
    tk.Entry(frm,textvariable=cl_gui,bg="#3B82F6",fg="#FFFFFF",font=("Segoe UI", 11)).grid(column=1,row=2,sticky="ew",padx=4)
    tk.Label(frm,text="Storage Size(XX GB)",bg="#121212",fg="#E5E7EB",font=("Segoe UI", 10)).grid(column=2,row=1,sticky="ew")
    tk.Entry(frm,textvariable=size_gui,bg="#3B82F6",fg="#FFFFFF",font=("Segoe UI", 11)).grid(column=2,row=2,sticky="ew",padx=4)
    tk.Button(frm,text="Search",width=25,command=call,bg="#3B82F6",fg="#FFFFFF",font=("Segoe UI", 11)).grid(column=1,row=3,pady=15,sticky="ew")
    tk.Button(frm,text="Quit",command=root.destroy,bg="#3B82F6",fg="#FFFFFF",font=("Segoe UI", 11)).grid(column=0,row=4)
    tk.Button(frm,text="Clear",command=clear,bg="#3B82F6",fg="#FFFFFF",font=("Segoe UI", 11)).grid(column=2,row=4)
    tk.Label(frm,text="a",textvariable=summary,bg="#121212",fg="#E5E7EB",font=("Consolas", 10)).grid(column=0,row=6,sticky="ew",columnspan=3)
    
    root.mainloop()

def main():
    gui()


if __name__ == "__main__":
    main()