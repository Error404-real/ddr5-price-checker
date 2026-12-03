#I love ddr5 ram
#TODO 
#1. for line 17-28 make the validation check cleaner by creating a helper function in Ram class
#2. def price_lookup(self) <---- it will return a price from all_ram_price that suits the inputted Speed,CL,Size
#3. use tkinter to make a gui window


from bs4 import BeautifulSoup
from tkinter import *
from tkinter import ttk 
import re
import sys
import os
import requests
import time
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
        with open("ddr5_ram_prices_hk.json","r", encoding="utf-8") as file:
            backup = json.load(file)
        User_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"
        timeout_value = 10
        url = "https://www.price.com.hk/category.php?c=100027"
        try:
            html = requests.get(url, headers={"User-Agent":User_agent},timeout=timeout_value)
            parsed = BeautifulSoup(html.text, "html.parser")
            hits = []
            hitted = set()
            for script in parsed.find_all("script"):
                script_text = script.get_text().lower() or ""
                if "ddr5" in script_text:
                    for match in re.finditer(r"[^\"{}\[\]]*ddr5[^\"{}\[\]]*", script_text, re.IGNORECASE):
                        clean_name = " ".join(match.group().split())
                        new_area = script_text[match.end() : match.end() + 30]
                        price_match = re.search(r"(?:hk\$|\$)?\s*(\d{1,3}(?:,\d{3})*|\d+)(?:\.\d{1,2})?", new_area, re.IGNORECASE)
                        clean_price = None
                        if price_match:
                            dirty_price = price_match.group(1).replace(",","")
                            clean_price = int(dirty_price)
                        if clean_name and clean_name not in hitted:
                            hitted.add(clean_name)
                            hits.append({"name":clean_name,"price_avg":clean_price})
            return hits if hits else backup
        except requests.RequestException:
            return backup
        

def main():
    sp = input("speed")
    cl_ = input("CL")
    size_ = input("size")
    hi = Ram(sp,cl_,size_)
    print(hi.speed)
    print(hi.CL)
    print(hi.size)
    print(hi)
    print(hi.all_ram_prices())


if __name__ == "__main__":
    main()